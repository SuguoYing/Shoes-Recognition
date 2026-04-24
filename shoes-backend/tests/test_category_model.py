#!/usr/bin/env python3
"""
测试 fastai 类别分类模型

使用方法:
    cd shoes-backend
    python tests/test_category_model.py
"""

import os
import sys
from pathlib import Path

# 设置UTF-8编码
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(project_root))

# 修复 Windows 路径问题
import pathlib
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath

from fastai.vision.all import load_learner

# 模型路径
model_path = project_root / "models" / "shoe-type-detection" / "shoes-recognizer-v4.pkl"
image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"

print("=" * 70)
print("FastAI Category Model Test")
print("=" * 70)

print(f"\n[Model Path]: {model_path}")
print(f"   Exists: {model_path.exists()}")
print(f"[Image Path]: {image_path}")
print(f"   Exists: {image_path.exists()}")

if not model_path.exists():
    print("\n[ERROR] Model file not found!")
    sys.exit(1)

if not image_path.exists():
    print("\n[ERROR] Image file not found!")
    sys.exit(1)

# 加载模型
print("\n" + "-" * 70)
print("Loading model...")
print("-" * 70)

try:
    model = load_learner(str(model_path))
    print("[OK] Model loaded successfully!")
    
    # 获取类别信息
    if hasattr(model, 'dls'):
        vocab = model.dls.vocab
    elif hasattr(model, 'vocab'):
        vocab = model.vocab
    else:
        vocab = []
    
    print(f"\n[Categories]: {len(vocab)}")
    print(f"[Category List]:")
    for i, category in enumerate(vocab):
        print(f"   {i:2d}. {category}")
    
except Exception as e:
    print(f"\n[ERROR] Failed to load model: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试预测
print("\n" + "-" * 70)
print("Testing prediction...")
print("-" * 70)

try:
    # 使用模型预测
    result = model.predict(str(image_path))
    category, idx, probs = result
    
    print(f"\n[OK] Prediction successful!")
    print(f"\n[Prediction Result]:")
    print(f"   Category: {category}")
    print(f"   Index: {idx}")
    print(f"   Confidence: {float(probs[idx]):.4f} ({float(probs[idx])*100:.2f}%)")
    
    # 显示前5个最可能的类别
    print(f"\n[Top 5 Predictions]:")
    # 将 probs 转换为列表并获取索引
    prob_list = probs.tolist() if hasattr(probs, 'tolist') else list(probs)
    indexed_probs = [(i, p) for i, p in enumerate(prob_list)]
    sorted_probs = sorted(indexed_probs, key=lambda x: x[1], reverse=True)
    
    for i, (idx, prob) in enumerate(sorted_probs[:5], 1):
        category_name = vocab[idx] if idx < len(vocab) else f"Unknown({idx})"
        print(f"   {i}. {category_name}: {prob:.4f} ({prob*100:.2f}%)")
    
    print("\n" + "=" * 70)
    print("[DONE] Test completed!")
    print("=" * 70)
    
except Exception as e:
    print(f"\n[ERROR] Prediction failed: {e}")
    import traceback
    traceback.print_exc()
