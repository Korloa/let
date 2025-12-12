import logging
import math
from typing import List,Optional,Tuple,Union
import torch
import torch.nn.functional as Func

import torch.utils.checkpoint
from torch import nn
import os
import pandas as pd

from torch.utils.data import IterableDataset,Dataset
import json
import numpy as np
from transformers import PreTrainedModel
from transformers.modeling_outputs import CausalLMOutputWithPast
from transformers import PretrainedConfig
from transformers import Trainer,TrainingArguments,AutoModelForCausalLM,AutoTokenizer,DefaultDataCollator,DataCollatorForTokenClassification, AutoConfig

from dataset import Pretrain_dataset

class RMSnorm(nn.Module):
    def __init__(self,hidden_size,eps=1e-6):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(hidden_size))
        self.variance_epsilon = eps
    def forward(self,hidden_states):
        hidden_states = hidden_states.float() 
        #强制将数据类型转换为torch.float32
        variance = hidden_states.pow(2).mean(-1, keepdim=True)

        hidden_states = hidden_states * torch.rsqrt(variance+self.variance_epsilon)

        return self.weight * hidden_states.float()
        #epsilon数值稳定项
        3
        #KEEP_DIM 可以很好地满足广播除法当期中一个维度相同或者有一个维度为1
        # Reciprocal Square Root 倒数平方根 rsqrt(x) = 1 / sqrt(x)

### Rope 旋转位置编码相关函数 Begin ###

def rotate_half(x):
    x1,x2 = x.chunk(2,dim=-1)
    return torch.cat((-x2,x1),dim=-1)
    
def apply_rotate(q,k,cos,sin,unsqueeze_dim=2):
    #[seq,dim] -> [1,seq,dim]
    # q[b,s,head_nums,head_dims]
    cos = cos.unsqueeze(unsqueeze_dim)
    sin = sin.unsqueeze(unsqueeze_dim)
    # cos -> [1,seq,1,dim]

    #[x1,x2] [-x2,x1] [x1cos - x2sin , x1sin + x2cos] 这表示了二维空间中的旋转变换
    #v' = r[cos(φ+θ), sin(φ+θ)]
    #   = r[cosφcosθ - sinφsinθ, sinφcosθ + cosφsinθ]
    #   = [x1cosθ - x2sinθ, x1sinθ + x2cosθ]
    q_embed = (q * cos) + (rotate_half(q) * sin)
    k_embed = (k * cos) + (rotate_half(k) * sin)

    return q_embed,k_embed

class RotaryEmbedding(nn.Module):
    def __init__(self,dim,max_seq_len):
        super().__init__()
        self.dim  = dim
        self.max_seq_len = max_seq_len
        inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2).float() / dim))
        t = torch.arange(self.max_seq_len).float().unsqueeze(1)
        # freqs = torch.matmul(t, inv_freq.unsqueeze(0))  # [max_seq_len, dim/2]
        freqs = t @ inv_freq.unsqueeze(0)
        # freqs []
        freqs = torch.cat((freqs, freqs), dim=-1)  # [max_seq_len, dim]
        self.register_buffer("cos_cached", freqs.cos())#persistent=False
        self.register_buffer("sin_cached", freqs.sin())

    def forward(self,q,k):
        cos = self.cos_cached[:q.shape[1],:].unsqueeze(0)
        sin = self.sin_cached[:q.shape[1],:].unsqueeze(0)
        return apply_rotate(q,k,cos,sin)

### RoPE End ###


### MHA MQA GQA Begin ###

def repeat_kv(hidden_states,n_rep):
    batch,slen,head_nums,head_dims = hidden_states.shape
    if(n_rep == 1):
        return hidden_states
    
    # expand 维度扩展 repeat 重复 但是expand不会真正复制数据，只是改变视图

    #hidden_states = hidden_states.unsqueeze(2).expand(batch,slen,head_nums,n_rep,head_dims)
    # 这里的 unsqueeze(2) 不对 应该是 3 才对
    # RuntimeError: The expanded size of the tensor (2) must match the existing size (8) at non-singleton dimension 3. 
    #  Target sizes: [128, 1023, 8, 2, 32]. 
    #  Tensor sizes: [128, 1023, 1, 8, 32]
    hidden_states = hidden_states[:, :, :, None, :].expand(batch, slen, head_nums, n_rep, head_dims)
    return hidden_states.reshape(batch,slen,head_nums*n_rep,head_dims)  


class Attention(nn.Module):
    def __init__(self,config):
        super().__init__()
        self.config = config

        self.dropout = self.config.dropout
        self.hidden_size = self.config.hidden_size
        self.head_nums = self.config.head_nums
        self.head_dims = getattr(self.config,"head_dims",self.hidden_size//self.head_nums)
        #getattr self.config中head_dims存在则应用,否则则传递第三个参数
        #GQA是一种对标准多头注意力的优化
        #MHA Muti-Head Attention
        #GQA Q和K,V不是一一对应的，共享K,V头
        self.key_value_heads = self.config.key_value_heads
        self.groups_nums = self.head_nums // self.key_value_heads

        self.k_cache,self.v_cache = None,None
        
        #因果掩码
        self.is_casual = True
        self.flash_attn = self.config.flash_attn

        self.q_proj =  nn.Linear(self.hidden_size,self.head_nums*self.head_dims)
        self.k_proj =  nn.Linear(self.hidden_size,self.key_value_heads*self.head_dims)
        self.v_proj =  nn.Linear(self.hidden_size,self.key_value_heads*self.head_dims)
        self.o_proj =  nn.Linear(self.head_nums*self.head_dims,self.hidden_size)

        self.residual_dropout = nn.Dropout(self.dropout)
        self.attn_dropout  = nn.Dropout(self.dropout)

        self.rotary_embed = RotaryEmbedding(self.head_dims,self.config.max_seq_len)

    def forward(self,hidden_states,use_kv_cache=False):
        b,s,_ = hidden_states.shape             #self.training 是控制 Dropout层和BatchNorm层的开关
        if use_kv_cache and self.eval():            #推理阶段,识别推理阶段的两个特征
            if self.k_cache is None and self.k_cache.shape[1] != s-1:  #第一次推理或者是新的一轮对话
                q,k,v = self.q_proj(hidden_states),self.v_proj(hidden_states),self.v_proj(hidden_states)
            else:                           #非第一次推理，使用缓存的kv
                token = hidden_states[:, -1:, :]
                q = torch.cat((torch.zeros_like(hidden_states[:, :-1, :]), self.q_proj(token)), dim=1)
                k = torch.cat((self.k_cache, self.k_proj(token)), dim=1)
                v = torch.cat((self.v_cache, self.v_proj(token)), dim=1)
            # V 所有的历史值向量
            self.k_cache = k
            self.v_cache = v

        # ESHLIBVERSelse: ????
        # 这些都是对最后一层就行操作
        else:
            q = self.q_proj(hidden_states)
            k = self.k_proj(hidden_states)
            v = self.v_proj(hidden_states)

        q  = q.view(b,s,self.head_nums,self.head_dims)
        k  = k.view(b,s,self.key_value_heads,self.head_dims)
        v  = v.view(b,s,self.key_value_heads,self.head_dims)

        # 不用对v进行RoPE编码，因为v只是传递信息的载体，不参与相似度计算
        # q,k才是参与相似度计算的向量
        # q是查询，k是键值，v是值

        q,k = self.rotary_embed(q,k)

        k = repeat_kv(k,self.groups_nums)
        v = repeat_kv(v,self.groups_nums)

        q = q.transpose(1,2)   # b,head_nums,s,head_dims
        k = k.transpose(1,2)   # b,head_nums,s,head_dims 
        v = v.transpose(1,2)   # b,head_nums,s,head_dims

        if self.flash_attn and torch.cuda.is_available():
            output = Func.scaled_dot_product_attention(
                q, k, v, attn_mask=None, 
                dropout_p=self.dropout if self.training else 0.0, 
                is_casual=self.is_casual) 
        else:
            # torch.full 用于创建指定形状和填充量的张量
            mask = torch.full((1,1,config.max_seq_len,config.max_seq_len),float('-inf'))
            mask = torch.triu(mask,diagonal=1)

            scores = torch.matmul(q,k.transpose(-2,-1)) / math.sqrt(self.head_dims)
            scores += mask[:,:,:s,:s]
            scores = Func.softmax(scores.float(),dim=-1).type_as(scores) #保持数据类型一致
            scores = self.attn_dropout(scores)
            # scores [b,head_nums,s,s]
            output = torch.matmul(scores,v)
            # output [b,head_nums,s,head_dims]
            # diagonal=1 表示上三角矩阵的第一条对角线以上的位置
            # diagonal=0 表示主对角线
            # diagonal=-1 表示主对角线以下的一条对角线
            # diagonal=n 表示主对角线以上的第n条对角线
            # torch.matmul 矩阵乘法
            # matrix multiplication
            # (n) * (n) = (0)
            # (n) * (n,m) = (1,m)
            # (n,m) * (m) = (n)


        output = output.transpose(1,2).contiguous().view(b,s,self.head_nums*self.head_dims)
        # contiguous() 确保内存连续性，方便后续的view操作,transpose交换维度
        output = self.o_proj(output)
        # 映射到原始hidden_size维度
        output = self.residual_dropout(output)

        return output

# 8个DecoderLayer Inputs ------> Input_ids -------> x1 ----> 8*DecoderLayer   ------>   outputs_ids  ----> output                
#                      Tokenizer          Embedding         Transformer+MLP    Decoder              Tokenizer
#                                                           线性变换+非线性变换                                          
# Core Components ROPE 旋转位置编码
class DecoderLayer(nn.Module):
    def __init__(self,config,layer_idx):
        super().__init__()
        self.hidden_size = config.hidden_size
        self.self_attn = Attention(config)
        self.mlp = MLP(config)
        self.input_layernorm = RMSnorm(self.hidden_size)
        self.post_attn_layernorm = RMSnorm(self.hidden_size)
        self.layer_idx = layer_idx
    def forward(self,hidden_states,use_kv_cache):
        # Norm -> 残差 感觉这个顺序有点反了，为什么非要这样呢
        # Part I
        residual = hidden_states    
        hidden_states = self.input_layernorm(hidden_states)  
        hidden_states = self.self_attn(
            hidden_states = hidden_states,
            use_kv_cache = use_kv_cache
        )
        hidden_states += residual

        # Part II
        residual = hidden_states
        hidden_states = self.post_attn_layernorm(hidden_states)
        hidden_states = self.mlp(hidden_states)
        hidden_states += residual

        return hidden_states # OUTPUT

class MLP(nn.Module):
    def __init__(self,config):
        super().__init__()
        self.config = config
        self.hidden_size =  self.config.hidden_size
        self.intermediate_size = self.config.intermediate_size
        self.mlp_bias = self.config.mlp_bias
        self.gate_proj = nn.Linear(self.hidden_size,self.intermediate_size,bias =self.mlp_bias) 
        self.up_proj = nn.Linear(self.hidden_size,self.intermediate_size,bias=self.mlp_bias)
        self.down_proj = nn.Linear(self.intermediate_size,self.hidden_size,bias= self.mlp_bias)
    #gate_proj 是一个门控系统，用于非线性地控制每个分向量的模型注意力程度，不直接作用于输出本身，是
    #传统Transformer架构的一个改进，增强模型输出的稳定性
    def forward(self,x):
        down_proj = self.down_proj(Func.silu(self.gate_proj(x))*self.up_proj(x))
        return down_proj          

#? nn.Module 都要 super.__init__() 那PretrainedModel PretrainedConfig 为什么不需要呢
# LLM 语言头 相较于模型架构，更多是模型输出控制逻辑
class Let(PreTrainedModel):
    def __init__(self,config):
        super().__init__(config)

        self.config = config
        self.hidden_size = self.config.hidden_size
        self.vocab_size = self.config.vocab_size
        self.n_layers = self.config.n_layers

        self.embedding = nn.Embedding(self.config.vocab_size,self.config.hidden_size)
        self.dropout = nn.Dropout(self.config.dropout)
        self.layers = torch.nn.ModuleList()
        for layer_idx in range(self.n_layers):
            self.layers.append(DecoderLayer(self.config,layer_idx))
        self.norm = RMSnorm(self.hidden_size)
        self.output = nn.Linear(self.hidden_size,self.vocab_size)
        self.embedding.weight = self.output.weight  # 权重共享    
        self.loss = None 

    def _init_weights(self,module):
        if isinstance(module,nn.Linear):
            torch.nn.init.normal_(module.weight,mean=0.0,std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module,nn.Embedding):
            torch.nn.init.normal_(module.weight,mean=0.0,std=0.02)
            # mean代表平均值 std代表标准差

    def forward(self,input_ids,labels,use_kv_cache=False):
        hidden_states = self.embedding(input_ids)
        hidden_states = self.dropout(hidden_states)
        for idx,layer in enumerate(self.layers):
            hidden_states = layer(
                hidden_states = hidden_states,
                use_kv_cache = use_kv_cache
            )
        hidden_states = self.norm(hidden_states)

        if labels is not None:
            logits = self.output(hidden_states)
            self.loss = Func.cross_entropy(logits.view(-1, logits.size(-1)), labels.view(-1), ignore_index=0) 
        # self.apply 是一个
        else:
            logits = self.output(hidden_states[:, [-1], :]) # 只取最后一个token的logits用于推理
            # 不加 [-1] 会导致退化成[B,S,T] -> [B,T]
            self.loss = None
        return CausalLMOutputWithPast(
            loss = self.loss,
            logits = logits,
            past_key_values = None )

    @torch.inference_mode()
    def generate(self,inputs,eos,max_new_tokens,temperature=0.7,top_k=None,stream=True,repetition_penalty=1.0,use_kv_cache=True):

        input_ids = inputs['input_ids']
        labels = inputs['labels']
        s = input_ids.shape[1]
        while input_ids.shape[1] < max_new_tokens - 1:
            inference_res = self(input_ids=input_ids,labels=labels,use_kv_cache=use_kv_cache)
            logits = inference_res.logits
            logits = logits[:, -1, :] 

            ### 这里是重复惩罚的实现 但是目前只适用于一个序列，可以增加外层循环来应用所有序列
            for token in set(input_ids.tolist()[0]):
                logits[0, token] /= repetition_penalty

            if temperature == 0.0:
                _,idx_next = torch.topk(logits, k=1, dim=-1)
                # topk 返回前k个最大值及其索引 k=1就取1个最大值
                # 忽略最大值，而是取其索引
            else:
                # 我一直认为temperature缩放后，各个token的概率的相对大小不变，没什么作用，
                # 但虽然相对大小不变，但是通过调整temperature，会调整概率的相对分布大小，
                # 高temperature会使得第一个token概率降低，低的反而会使他变高
                logits = logits / temperature
                if top_k is not None:
                    v,_ = torch.topk(logits, min(top_k, logits.size(-1)))
                    logits[logits < v[:, [-1]]] = -float('Inf')
                probs = Func.softmax(logits,dim=-1)
                idx_next = torch.multinomial(probs, num_samples=1,generator=None)
                # multionmial 根据概率分布进行采样，num_samples采样数量
                # generator 随机数生成器 None表示使用默认生成器 
                # 除了None,还可以传入torch.Generator对象
            
            if idx_next == eos:
                break

            input_ids = torch.cat([input_ids,idx_next],dim=-1)
            if stream:
                yield input_ids[:,s:]
            
        if not stream:
            yield input_ids[:,s:]

#Let继承PreTrainedModel
#Config继承PreTrainedConfig
#可以接入 Hugging Face Transfomrer强大的生态
#PretrainedModel PretrainedConfig 可以使用 AutoConfig,AutoModel等父类函数，大大地简化模型运行流程

class Config(PretrainedConfig):
    model_type = "let_v1"

    def __init__(self,
                hidden_size = 512,
                vocab_size = 3200,
                n_layers = 8,
                dropout = 0.0,
                flash_attn = True,
                head_nums = 16,
                key_value_heads = 8,
                max_seq_len = 1024,
                mlp_bias = False,
                intermediate_size = 2048,
                attn_bias = False,
                **kwargs):
        #kwargs 是python中常见的用法，这里的具体作用为打包Config类不需要的参数直接传递给父类，
        # 让父类去解包，这样Config类就不用去关心具体的参数内容！自定义的初始化和父类的初始化分别进行！好聪明的做法
            self.hidden_size  = hidden_size
            self.head_nums = head_nums
            self.key_value_heads  = key_value_heads
            
            self.vocab_size = vocab_size
            self.max_seq_len = max_seq_len

            self.n_layers = n_layers

            self.attn_bias = attn_bias
            self.mlp_bias = mlp_bias
            self.flash_attn  = flash_attn
            
            self.intermediate_size = intermediate_size 

            self.dropout = dropout

            super().__init__(**kwargs)



# 该代码如果使用Flask,Gunicorn等传统框架进行部署时，即便具有Worker并发模式，但是本质上并没有共享Kv_Cache
if __name__ == "__main__":
    config = Config()
    model =  Let(config)
    #print加f字符串格式化，允许在字符串中直接嵌入变量和表达式
    #model.parameters() 返回一个迭代器，包括模型的所有参数
    print(f"Model Parameters: {sum(p.numel() for p in model.parameters())/1_000_000:.2f}M")   #百万张量

    dataCollecetor = DefaultDataCollator()
    tokenizer = AutoTokenizer.from_pretrained("f:/AI/LLM/tokenizer",use_fast=True)
    args = TrainingArguments(
        output_dir = "f:/AI/LLM/saved_model",
        num_train_epochs= 16,
        do_train = True,
        per_device_train_batch_size= 128,
        gradient_accumulation_steps= 8,
        logging_steps= 100,
        report_to= ["tensorboard"],
        save_total_limit= 5,
        bf16 = False, # 是否使用 bfloat16 进行训练 CPU上就关闭这个
        learning_rate= 2e-4,
        lr_scheduler_type= "cosine",
        dataloader_num_workers =8, 
        dataloader_pin_memory = True,
        save_safetensors=False,
    )
    #为什么这里 save_safetensors=False ？ 因为safetensors保存格式更安全，但有时不兼容某些模型
    dataset = Pretrain_dataset(
        data_path = "f:/AI/LLM/datasets/pretrain_hq.jsonl",
        tokenizer = tokenizer,
        max_seq_len = 1024
    )

    trainer = Trainer(
        model = model,
        args = args,
        train_dataset= dataset,
        data_collator= dataCollecetor,
    )

    trainer.train(resume_from_checkpoint=None)
    #为什么要设置resume_from_checkpoint=None ？ 因为这样可以确保每次训练都是从头开始，而不是从之前的检查点继续
    trainer.save_model("f:/AI/LLM/saved_model/model1")
    trainer.save_state()