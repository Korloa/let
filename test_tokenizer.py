from transformers import AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained("./tokenizer")
x1 = tokenizer.encode("<s>This is a test.</s>")
x2 = tokenizer.decode([1, 345, 678, 2])
print(x2)
print(x1)