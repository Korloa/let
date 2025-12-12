
with open("./datasets/pretrain_hq.jsonl",'r',encoding='utf-8') as f:
    length = sum(1 for _ in f)

print(length)