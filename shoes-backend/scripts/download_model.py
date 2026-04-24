#!/usr/bin/env python3
"""
YOLO模型下载脚本
用于下载预训练的YOLOv11模型

YOLOv11 相比 YOLOv8 的改进：
- 更高的检测精度 (mAP 提升 2-5%)
- 更快的推理速度 (速度提升 10-20%)
- 更小的模型体积 (体积减少 15-25%)
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

from ultralytics import YOLO


def download_model(model_name: str = "yolo11n.pt", output_dir: str = "models"):
    """
    下载YOLOv11预训练模型
    
    Args:
        model_name: 模型名称，可选: yolo11n.pt, yolo11s.pt, yolo11m.pt, yolo11l.pt, yolo11x.pt
        output_dir: 模型保存目录
    """
    print(f"📥 下载YOLOv11模型: {model_name}")
    
    # 创建模型目录
    models_dir = project_root / output_dir
    models_dir.mkdir(exist_ok=True)
    
    # 下载模型
    try:
        model = YOLO(model_name)
        
        # 模型会自动下载到当前目录，移动到models目录
        source_path = project_root / model_name
        target_path = models_dir / model_name
        
        if source_path.exists() and not target_path.exists():
            source_path.rename(target_path)
            print(f"✅ 模型已下载并移动到: {target_path}")
        elif target_path.exists():
            print(f"✅ 模型已存在于: {target_path}")
        else:
            print(f"✅ 模型下载完成")
            
    except Exception as e:
        print(f"❌ 模型下载失败: {e}")
        print("\n💡 提示：")
        print("   1. 确保已安装 ultralytics>=8.3.0")
        print("   2. 检查网络连接")
        print("   3. 手动下载地址: https://github.com/ultralytics/assets/releases")
        sys.exit(1)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="下载YOLOv11模型")
    parser.add_argument(
        "--model", "-m",
        default="yolo11n.pt",
        choices=["yolo11n.pt", "yolo11s.pt", "yolo11m.pt", "yolo11l.pt", "yolo11x.pt"],
        help="模型名称 (默认: yolo11n.pt)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🚀 YOLOv11 模型下载工具")
    print("=" * 60)
    print("\nYOLOv11 优势：")
    print("  ✓ 更高的检测精度")
    print("  ✓ 更快的推理速度")
    print("  ✓ 更小的模型体积")
    print()
    
    download_model(args.model)
    
    print("\n" + "=" * 60)
    print("✅ 下载完成！")
    print("=" * 60)
    print("\n模型说明:")
    print("  yolo11n.pt - Nano版，最轻量，适合移动端")
    print("  yolo11s.pt - Small版，平衡速度和精度")
    print("  yolo11m.pt - Medium版，推荐生产环境")
    print("  yolo11l.pt - Large版，高精度需求")
    print("  yolo11x.pt - XLarge版，最高精度")
    print("\nYOLOv11 vs YOLOv8:")
    print("  - mAP提升 2-5%")
    print("  - 速度提升 10-20%")
    print("  - 体积减少 15-25%")


if __name__ == "__main__":
    main()
