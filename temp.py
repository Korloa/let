# 计算模型参数量

import torch.nn as nn

model  = nn.Linear(in_features=10,out_features=5)

print(sum(p.numel() for p in model.parameters()))  # 55

