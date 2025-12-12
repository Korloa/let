import json
import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体（避免中文乱码）
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

def parse_loss_file(file_path):
    """
    解析loss.txt文件，提取epoch、loss、grad_norm、learning_rate
    """
    epochs = []
    losses = []
    grad_norms = []
    learning_rates = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            # 去除行首尾空格和多余字符，转换为字典
            line = line.strip()
            if not line:
                continue
            # 替换单引号为双引号，确保JSON格式合法
            line = line.replace("'", '"')
            try:
                data = json.loads(line)
                epochs.append(data['epoch'])
                losses.append(data['loss'])
                grad_norms.append(data['grad_norm'])
                learning_rates.append(data['learning_rate'])
            except json.JSONDecodeError as e:
                print(f"解析行失败: {line}, 错误: {e}")
                continue
    
    return np.array(epochs), np.array(losses), np.array(grad_norms), np.array(learning_rates)

def plot_metrics(epochs, losses, grad_norms, learning_rates):
    """
    绘制三种指标曲线：损失、梯度范数、学习率
    """
    # 创建3个子图，共享x轴（epoch）
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
    
    # 1. 损失曲线
    ax1.plot(epochs, losses, color='#e74c3c', linewidth=2, marker='o', markersize=3, label='Loss')
    ax1.set_ylabel('损失值 (Loss)', fontsize=12)
    ax1.set_title('训练损失曲线', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='best')
    
    # 2. 梯度范数曲线
    ax2.plot(epochs, grad_norms, color='#3498db', linewidth=2, marker='s', markersize=3, label='Grad Norm')
    ax2.set_ylabel('梯度范数 (Grad Norm)', fontsize=12)
    ax2.set_title('梯度范数变化曲线', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='best')
    
    # 3. 学习率曲线
    ax3.plot(epochs, learning_rates, color='#2ecc71', linewidth=2, marker='^', markersize=3, label='Learning Rate')
    ax3.set_xlabel('训练轮数 (Epoch)', fontsize=12)
    ax3.set_ylabel('学习率 (Learning Rate)', fontsize=12)
    ax3.set_title('学习率衰减曲线', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(loc='best')
    
    # 调整子图间距
    plt.tight_layout()
    # 保存图片（可选）
    plt.savefig('training_metrics.png', dpi=300, bbox_inches='tight')
    # 显示图片
    plt.show()

if __name__ == "__main__":
    # 替换为你的loss.txt文件路径
    file_path = "loss.txt"
    
    # 解析文件
    epochs, losses, grad_norms, learning_rates = parse_loss_file(file_path)
    
    # 打印基本统计信息（可选）
    print(f"数据点数量: {len(epochs)}")
    print(f"最小损失值: {np.min(losses):.4f} (Epoch: {epochs[np.argmin(losses)]:.2f})")
    print(f"初始学习率: {learning_rates[0]:.6f}, 最终学习率: {learning_rates[-1]:.6f}")
    
    # 绘制图像
    plot_metrics(epochs, losses, grad_norms, learning_rates)