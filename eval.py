from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
import torch
from train import LLM, Config

TOKENIZER_PATH = ''
MODEL_PRETRAIN_PATH = ''
MODEL_SFT_PATH = ''
t = AutoTokenizer.from_pretrained(TOKENIZER_PATH)
AutoConfig.register("small_model", Config)
AutoModelForCausalLM.register(Config, LLM)

# 预训练模型测试

model = AutoModelForCausalLM.from_pretrained(MODEL_PRETRAIN_PATH)
input_data = [t.bos_token_id] + t.encode('1+1等于')
# 此时的input_data是一个列表，形如[1, 345, 678, 2]
print(input_data)                                                                                           #20代表max_new_tokens                            
for token in model.generate({"input_ids":torch.tensor(input_data).unsqueeze(0), "labels":None}, t.eos_token_id, 20, stream=False,temperature=0.0, top_k=8):
    # unsqueeze(0) 在第0维增加一个维度，变成批量为1的输入 [1,s,t]
    print(t.decode(token[0]))

# 偏好优化模型测试
# model = AutoModelForCausalLM.from_pretrained(MODEL_SFT_PATH)
# input_data = t.apply_chat_template([{'role':'user', 'content':'1+1等于'}], add_generation_prompt=True)
# print(input_data)
# for token in model.generate({"input_ids":torch.tensor(input_data).unsqueeze(0), "labels":None}, t.eos_token_id, 200, stream=False,temperature=0.0, top_k=8):
#     print(t.decode(token[0]))


