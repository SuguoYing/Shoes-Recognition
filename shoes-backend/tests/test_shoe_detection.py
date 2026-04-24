#!/usr/bin/env python3
"""
测试 YOLO 鞋子检测模型

测试内容：
1. 加载鞋子检测模型 (shoe-detection/best.pt)
2. 检测图片中的鞋子
3. 裁切检测到的鞋子区域
4. 显示检测结果

使用方法:
    cd shoes-backend
    python tests/test_shoe_detection.py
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
model_path = project_root / "models" / "shoe-detection" / "best.pt"
image_path = project_root / "uploads" / "37a2cb6a-ffd0-4e02-9bdb-7435a044aa29.jpg"
output_dir = project_root / "tests" / "output"

print("=" * 70)
print("YOLO Shoe Detection Test")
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

# 创建输出目录
output_dir.mkdir(exist_ok=True)

# 加载模型
print("\n" + "-" * 70)
print("Loading YOLO model...")
print("-" * 70)

try:
    model = YOLO(str(model_path))
    print("[OK] Model loaded successfully!")
    print(f"   Model type: {model.task}")
    print(f"   Number of classes: {len(model.names)}")
    print(f"   Class names: {model.names}")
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
print(f"   Channels: {image.shape[2]}")

# 运行检测
print("\n" + "-" * 70)
print("Running detection...")
print("-" * 70)

try:
    results = model(image, conf=0.5)
    print(f"[OK] Detection completed!")
    
    # 解析检测结果
    detections = []
    for result in results:
        if result.boxes is None:
            continue
        
        boxes = result.boxes.xyxy.cpu().numpy()
        confidences = result.boxes.conf.cpu().numpy()
        class_ids = result.boxes.cls.cpu().numpy()
        
        print(f"\n   Detected {len(boxes)} object(s):")
        
        for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
            x1, y1, x2, y2 = map(int, box)
            class_name = result.names.get(int(cls_id), f"class_{int(cls_id)}")
            
            print(f"\n   Object #{i+1}:")
            print(f"      Class: {class_name}")
            print(f"      Confidence: {conf:.2%}")
            print(f"      Bounding box: ({x1}, {y1}) - ({x2}, {y2})")
            print(f"      Size: {x2-x1} x {y2-y1}")
            
            # 确保坐标在图片范围内
            h, w = image.shape[:2]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            
            # 裁切鞋子区域
            cropped = image[y1:y2, x1:x2]
            
            detections.append({
                'bbox': (x1, y1, x2, y2),
                'confidence': conf,
                'class': class_name,
                'cropped': cropped,
                'index': i
            })

except Exception as e:
    print(f"\n[ERROR] Detection failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 保存结果
print("\n" + "-" * 70)
print("Saving results...")
print("-" * 70)

# 绘制检测框的原始图片
image_with_boxes = image.copy()
for det in detections:
    x1, y1, x2, y2 = det['bbox']
    conf = det['confidence']
    
    # 绘制矩形框
    cv2.rectangle(image_with_boxes, (x1, y1), (x2, y2), (0, 255, 0), 2)
    
    # 绘制标签
    label = f"{det['class']}: {conf:.2%}"
    label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
    label_y = y1 - 10 if y1 - 10 > 10 else y1 + 20
    cv2.rectangle(image_with_boxes, (x1, label_y - label_size[1] - 5), 
                  (x1 + label_size[0], label_y + 5), (0, 255, 0), -1)
    cv2.putText(image_with_boxes, label, (x1, label_y), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)

# 保存带检测框的图片
output_path = output_dir / "detection_result.jpg"
cv2.imwrite(str(output_path), image_with_boxes)
print(f"[OK] Saved detection result: {output_path}")

# 保存裁切的鞋子图片
for i, det in enumerate(detections):
    cropped_path = output_dir / f"cropped_shoe_{i+1}.jpg"
    cv2.imwrite(str(cropped_path), det['cropped'])
    print(f"[OK] Saved cropped shoe #{i+1}: {cropped_path}")
    print(f"   Cropped size: {det['cropped'].shape[1]} x {det['cropped'].shape[0]}")

# 总结
print("\n" + "=" * 70)
print("Test Summary")
print("=" * 70)
print(f"Total detections: {len(detections)}")
if detections:
    print(f"Average confidence: {sum(d['confidence'] for d in detections) / len(detections):.2%}")
    print(f"\nOutput files:")
    print(f"   - Detection visualization: {output_dir / 'detection_result.jpg'}")
    for i in range(len(detections)):
        print(f"   - Cropped shoe #{i+1}: {output_dir / f'cropped_shoe_{i+1}.jpg'}")
else:
    print("No shoes detected in the image.")

print("\n" + "=" * 70)
print("[DONE] Test completed!")
print("=" * 70)
