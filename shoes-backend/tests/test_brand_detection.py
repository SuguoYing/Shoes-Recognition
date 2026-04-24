#!/usr/bin/env python3
"""
测试 YOLO 鞋子品牌识别模型

测试内容：
1. 加载品牌识别模型 (shoe-brand-detection/best.pt)
2. 识别图片中的鞋子品牌
3. 显示所有可能的品牌及置信度

使用方法:
    cd shoes-backend
    python tests/test_brand_detection.py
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

import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO

# 路径配置
model_path = project_root / "models" / "shoe-brand-detection" / "best.pt"
# 使用之前鞋子检测裁切后的图片
image_path = project_root / "tests" / "output" / "cropped_shoe_1.jpg"
output_dir = project_root / "tests" / "output"

# 品牌名称映射（YOLO 原始标签 -> 中文显示名称）
brand_name_map = {
    'adidas': 'Adidas (阿迪达斯)',
    'anta': 'Anta (安踏)',
    'anta_0_00065': '361° (三六一度)',  # 注意：这是361度
    'erke': 'Erke (鸿星尔克)',
    'kappa': 'Kappa (卡帕)',
    'lining': 'Li-Ning (李宁)',
    'nb': 'New Balance (新百伦)',
    'nike': 'Nike (耐克)',
    'puma': 'Puma (彪马)',
    'xtep': 'Xtep (特步)'
}

print("=" * 70)
print("YOLO Shoe Brand Detection Test")
print("=" * 70)

print(f"\n[Model Path]: {model_path}")
print(f"   Exists: {model_path.exists()}")
print(f"[Image Path]: {image_path}")
print(f"   Exists: {image_path.exists()}")

if not model_path.exists():
    print("\n[ERROR] Model file not found!")
    sys.exit(1)

# 如果裁切图片不存在，使用原图
if not image_path.exists():
    image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
    print(f"[INFO] Using original image instead: {image_path}")

if not image_path.exists():
    print("\n[ERROR] Image file not found!")
    sys.exit(1)

# 创建输出目录
output_dir.mkdir(exist_ok=True)

# 加载模型
print("\n" + "-" * 70)
print("Loading YOLO brand detection model...")
print("-" * 70)

try:
    model = YOLO(str(model_path))
    print("[OK] Model loaded successfully!")
    print(f"   Model type: {model.task}")
    print(f"   Number of classes: {len(model.names)}")
    print(f"   Class names mapping:")
    for cls_id, name in model.names.items():
        display_name = brand_name_map.get(name, name)
        print(f"      {cls_id}: {name} -> {display_name}")
except Exception as e:
    print(f"\n[ERROR] Failed to load model: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 读取图片
print("\n" + "-" * 70)
print("Loading image...")
print("-" * 70)

image = cv2.imread(str(image_path))
if image is None:
    print("[ERROR] Failed to load image!")
    sys.exit(1)

print(f"[OK] Image loaded successfully!")
print(f"   Image size: {image.shape[1]} x {image.shape[0]} (width x height)")

# 运行品牌检测 - 使用更低的置信度阈值
print("\n" + "-" * 70)
print("Running brand detection...")
print("-" * 70)

try:
    # 尝试不同的置信度阈值
    for conf_threshold in [0.1, 0.05, 0.01]:
        print(f"\n   Trying confidence threshold: {conf_threshold}")
        results = model(image, conf=conf_threshold)
        
        # 解析检测结果
        detections = []
        for result in results:
            if result.boxes is None or len(result.boxes) == 0:
                continue
            
            boxes = result.boxes
            for i, box in enumerate(boxes):
                conf = float(box.conf.cpu().numpy()[0])
                cls_id = int(box.cls.cpu().numpy()[0])
                raw_brand = result.names.get(cls_id, f"class_{cls_id}")
                display_brand = brand_name_map.get(raw_brand, raw_brand)
                
                # 获取边界框坐标
                xyxy = box.xyxy.cpu().numpy()[0]
                x1, y1, x2, y2 = map(int, xyxy)
                
                detections.append({
                    'raw_brand': raw_brand,
                    'display_brand': display_brand,
                    'confidence': conf,
                    'bbox': (x1, y1, x2, y2),
                    'class_id': cls_id,
                    'index': i
                })
        
        if detections:
            print(f"   Found {len(detections)} detection(s) at threshold {conf_threshold}")
            break
        else:
            print(f"   No detections at threshold {conf_threshold}")
    
    if not detections:
        print("\n   No brand detected in the image at any threshold.")

except Exception as e:
    print(f"\n[ERROR] Detection failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 保存结果
print("\n" + "-" * 70)
print("Saving results...")
print("-" * 70)

if detections:
    # 绘制检测框的原始图片
    image_with_boxes = image.copy()
    
    # 按置信度排序，只显示最高置信度的几个
    detections_sorted = sorted(detections, key=lambda x: x['confidence'], reverse=True)
    
    print(f"\n   All detections (sorted by confidence):")
    for i, det in enumerate(detections_sorted, 1):
        print(f"      #{i}. {det['display_brand']} ({det['raw_brand']}) - {det['confidence']:.2%}")
    
    for det in detections_sorted[:3]:  # 只显示前3个
        x1, y1, x2, y2 = det['bbox']
        conf = det['confidence']
        brand = det['display_brand']
        
        # 绘制矩形框
        cv2.rectangle(image_with_boxes, (x1, y1), (x2, y2), (0, 255, 0), 3)
        
        # 绘制标签背景
        label = f"{brand}: {conf:.1%}"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        label_y = y1 - 10 if y1 - 10 > 10 else y1 + 30
        cv2.rectangle(image_with_boxes, 
                      (x1, label_y - label_size[1] - 5), 
                      (x1 + label_size[0], label_y + 5), 
                      (0, 255, 0), -1)
        
        # 绘制标签文字
        cv2.putText(image_with_boxes, label, (x1, label_y), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    # 保存带检测框的图片
    output_path = output_dir / "brand_detection_result.jpg"
    cv2.imwrite(str(output_path), image_with_boxes)
    print(f"\n[OK] Saved brand detection result: {output_path}")

# 总结
print("\n" + "=" * 70)
print("Test Summary")
print("=" * 70)
print(f"Total brand predictions: {len(detections)}")

if detections:
    # 按置信度排序显示
    detections_sorted = sorted(detections, key=lambda x: x['confidence'], reverse=True)
    
    print(f"\nTop predictions (sorted by confidence):")
    for i, det in enumerate(detections_sorted, 1):
        print(f"\n   #{i}. {det['display_brand']}")
        print(f"       Raw name: {det['raw_brand']}")
        print(f"       Confidence: {det['confidence']:.2%}")
    
    print(f"\nOutput files:")
    print(f"   - Brand detection visualization: {output_dir / 'brand_detection_result.jpg'}")
else:
    print("No brands detected in the image.")
    print("\nPossible reasons:")
    print("   - The shoe brand is not in the training dataset")
    print("   - The brand logo is not clearly visible")
    print("   - The image quality or angle is not optimal")

print("\n" + "=" * 70)
print("[DONE] Test completed!")
print("=" * 70)
