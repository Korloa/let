# simple_multinomial_demo.py
import torch
import torch.nn.functional as F

print("=" * 50)
print("简单的multinomial抽样演示")
print("=" * 50)

# 1. 基础示例：一维概率分布
print("\n1. 基础示例：一维概率分布")
print("-" * 30)

# 设置随机种子以便复现
torch.manual_seed(42)

# 3个token的概率：["苹果", "香蕉", "橙子"]
probs = torch.tensor([0.2, 0.5, 0.3])  # 苹果:20%, 香蕉:50%, 橙子:30%
fruits = ["苹果", "香蕉", "橙子"]

print(f"概率分布: {probs.tolist()}")
print("对应: 苹果(20%), 香蕉(50%), 橙子(30%)")

# 抽样1次
sample = torch.multinomial(probs, num_samples=1)
print(f"\n抽样1次结果: 索引 {sample.item()} -> '{fruits[sample.item()]}'")

# 抽样10次
samples = torch.multinomial(probs, num_samples=10,replacement=True)
print(f"抽样10次结果: 索引 {samples.tolist()}")

# 统计频率
from collections import Counter
counts = Counter(samples.tolist())
print("10次抽样统计:")
for idx, fruit in enumerate(fruits):
    count = counts.get(idx, 0)
    print(f"  {fruit}: {count}次 ({count/10 * 100:.0f}%)")

# 2. 二维示例：批处理
print("\n\n2. 二维示例：批处理（2个样本）")
print("-" * 30)

# 2个样本，每个样本有4个可能的token
batch_probs = torch.tensor([
    [0.1, 0.2, 0.3, 0.4],  # 样本1
    [0.4, 0.3, 0.2, 0.1]   # 样本2
])
labels = ["A", "B", "C", "D"]

print("概率分布:")
for i, probs in enumerate(batch_probs):
    print(f"  样本{i}: {probs.tolist()}")

# 每个样本抽样1次
batch_samples = torch.multinomial(batch_probs, num_samples=1)
print(f"\n抽样结果:")
for i, sample in enumerate(batch_samples):
    idx = sample.item()
    print(f"  样本{i}: 索引 {idx} -> '{labels[idx]}' (概率{batch_probs[i, idx]:.1%})")

# 3. 温度调整示例
print("\n\n3. 温度调整示例")
print("-" * 30)

# 模拟模型输出logits
logits = torch.tensor([2.0, 1.0, 0.5, 0.1])  # 4个token的原始分数
print(f"原始logits: {logits.tolist()}")

# 不同温度下的效果
temperatures = [0.5, 1.0, 2.0]

for temp in temperatures:
    scaled_logits = logits / temp
    probs = F.softmax(scaled_logits, dim=-1)
    
    print(f"\n温度={temp}:")
    print(f"  概率分布: {probs.tolist()}")
    print(f"  最高概率: {probs.max().item():.2%}")
    print(f"  最低概率: {probs.min().item():.2%}")
    
    # 抽样演示
    torch.manual_seed(42)  # 每次抽样用相同随机种子
    samples = torch.multinomial(probs, num_samples=5,replacement=True)
    print(f"  5次抽样结果: {samples.tolist()}")

# 4. Top-k过滤示例
print("\n\n4. Top-k过滤示例")
print("-" * 30)

torch.manual_seed(42)
logits = torch.tensor([3.0, 2.0, 1.0, 0.5, 0.1])
print(f"原始logits: {logits.tolist()}")
print(f"Top-3过滤:")

# 获取top-3
topk_values, topk_indices = torch.topk(logits, k=3)
print(f"  Top-3值: {topk_values.tolist()}")
print(f"  Top-3索引: {topk_indices.tolist()}")

# 过滤：只保留top-3，其他的设为负无穷
threshold = topk_values[-1]  # 第3大的值
filtered_logits = logits.clone()
filtered_logits[filtered_logits < threshold] = -float('inf')
print(f"  过滤后logits: {filtered_logits.tolist()}")

# 转换为概率
probs = F.softmax(filtered_logits, dim=-1)
print(f"  过滤后概率: {probs.tolist()}")

# 抽样
samples = torch.multinomial(probs, num_samples=5)
print(f"  5次抽样结果: {samples.tolist()}")

# 5. 简单文本生成模拟
print("\n\n5. 简单文本生成模拟")
print("-" * 30)

# 简单词汇表
vocab = {
    0: "I", 1: "love", 2: "hate", 3: "coding", 
    4: "sleeping", 5: ".", 6: "<END>"
}

# 模拟"我爱"后面的词的概率
logits = torch.tensor([0.2, 0.5, 0.1, 0.1, 0.05, 0.05, 0.0])  # "love"概率最高
probs = F.softmax(logits, dim=-1)

print("当前句子: 'I '")
print("下一个词的概率分布:")
for idx, word in vocab.items():
    if probs[idx] > 0:
        print(f"  '{word}': {probs[idx]:.1%}")

# 生成5个不同的句子
print("\n生成5个句子:")
for i in range(5):
    torch.manual_seed(i)  # 不同种子得到不同结果
    next_word_idx = torch.multinomial(probs, num_samples=1).item()
    next_word = vocab[next_word_idx]