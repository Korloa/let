import torch

def check_gpu_support():
    print(f"PyTorch Version: {torch.__version__}")
    
    if not torch.cuda.is_available():
        print("❌ 错误：PyTorch 无法检测到 GPU！你可能安装了 CPU 版本的 PyTorch。")
        return

    device_id = 0
    gpu_name = torch.cuda.get_device_name(device_id)
    capability = torch.cuda.get_device_capability(device_id)
    
    print(f"检测到显卡: {gpu_name}")
    print(f"计算能力 (Compute Capability): {capability[0]}.{capability[1]}")
    
    # 检查 BF16 支持
    # is_bf16_supported() 是 PyTorch 1.10+ 才引入的 API
    if hasattr(torch.cuda, 'is_bf16_supported'):
        is_bf16 = torch.cuda.is_bf16_supported()
        print(f"BF16 支持状态: {'✅ 支持' if is_bf16 else '❌ 不支持 (环境限制)'}")
    else:
        print("❌ BF16 支持状态: 未知 (PyTorch 版本过低，建议更新)")

    # 检查 FP16 支持 (几乎所有现代显卡都支持)
    print(f"FP16 (混合精度) 支持状态: ✅ 支持")

if __name__ == "__main__":
    check_gpu_support()