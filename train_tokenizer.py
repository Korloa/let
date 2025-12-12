from re import L
from tokenizers import decoders,models,pre_tokenizers,trainers,Tokenizer
import os
import json

PATH = "./datasets/pretrain_hq.jsonl"
SAVE = "./pretrain"
NUM  = 200000

def read_data(path):
    with open(path,'r',encoding='utf-8') as f:
        for i,line in enumerate(f):
            if i>=NUM:
                break
            data =  json.loads(line)
            yield data['text']
            # yield让这个函数变为按需逐行生成数据,而不是一次性返回所有数据

tokenizer =  Tokenizer(models.BPE())
tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
#add_prefix_space=True 是为了句首单词和其他单词在形式上保持一致

special_tokens = ['<pad>','<unk>','<s>','</s>']

trainer = trainers.BpeTrainer(
    vocab_size= 3200,
    special_tokens= special_tokens,
    show_progress= True,
    initial_alphabet= pre_tokenizers.ByteLevel.alphabet()
)

texts = read_data(PATH)
tokenizer.train_from_iterator(texts,trainer)

tokenizer.decoder = decoders.ByteLevel()
os.makedirs(SAVE,exist_ok=True)
tokenizer.save(os.path.join(SAVE,"tokenizer.json"))

tokenizer.model.save(SAVE)

#python字典
config = {
    "add_bos_token":False,
    "add_eos_token":False,
    "add_prefix_space":True,
    "added_tokens_decoder":{
        "0":{
            "content": "<unk>",
            "lstrip": False,
            "normalized": False,
            "rstrip": False,
            "single_word": False,
            "special": True
        },
        "1":{
            "content": "<s>",
            "lstrip": False,
            "normalized": False,
            "rstrip": False,
            "single_word": False,
            "special": True
        },
        "2":{
            "content": "</s>",
            "lstrip": False,
            "normalized": False,
            "rstrip": False,
            "single_word": False,
            "special": True
        }
    },
    "additional_special_tokens": [],
    "bos_token": "<s>",
    "clean_up_tokenization_spaces": False,
    "eos_token": "</s>",
    "legacy": True,
    "model_max_length": 100000,
    "pad_token": None,
    "sp_model_kwargs": {},
    "spaces_between_special_tokens": False,
    "tokenizer_class": "PreTrainedTokenizerFast",
    "unk_token": "<unk>",
    "use_default_system_prompt": False,
    "chat_template": "{% if messages[0]['role'] == 'system' %}{% set system_message = messages[0]['content'] %}{% endif %}{% if system_message is defined %}{{ system_message }}{% endif %}{% for message in messages %}{% set content = message['content'] %}{% if message['role'] == 'user' %}{{ '<s>user\\n' + content + '</s>\\n<s>assistant\\n' }}{% elif message['role'] == 'assistant' %}{{ content + '</s>' + '\\n' }}{% endif %}{% endfor %}"
}

with open(os.path.join(SAVE, "tokenizer_config.json"), "w", encoding="utf-8") as config_file:
    json.dump(config, config_file, ensure_ascii=False, indent=4)    #4个空格缩进