# model_evaluation_simple.py - 无需pandas
from ultralytics import YOLO
import csv
import torch
from pathlib import Path
from datetime import datetime

def print_model_info(model_path):
    """打印模型完整信息"""
    print("=" * 70)
    print("YOLO11n 鞋子检测模型 - 详细评估报告")
    print("=" * 70)
    
    # 1. 加载模型
    print(f"\n[1] 模型加载")
    print(f"路径: {model_path}")
    model = YOLO(model_path)
    print(f"[OK] 模型加载成功")
    
    # 2. 模型架构
    print(f"\n[2] 模型架构参数")
    print(f"  任务类型: {model.task}")
    print(f"  模型版本: YOLO11n (Nano轻量级)")
    
    # 获取模型信息
    try:
        # 通过模型属性获取参数
        if hasattr(model, 'model') and hasattr(model.model, 'model'):
            m = model.model.model
            total_params = sum(p.numel() for p in m.parameters())
            trainable = sum(p.numel() for p in m.parameters() if p.requires_grad)
            print(f"  总参数量: {total_params:,}")
            print(f"  可训练参数: {trainable:,}")
            print(f"  模型大小: ~{total_params * 4 / 1024**2:.1f} MB (FP32)")
    except Exception as e:
        print(f"  (无法获取详细架构: {e})")
    
    # 3. 验证指标（核心）
    print(f"\n[3] 验证指标 (在验证集上)")
    print("-" * 70)
    
    metrics = model.val(
        data=r'd:\QQFiles\ShoeDetectionTrain\shoe-walking.v1i.yolov11\data.yaml',
        split='val',
        imgsz=640,
        batch=8,
        device=0,
        plots=False,
        verbose=False
    )
    
    box = metrics.box
    
    print(f"\n  📊 核心性能指标 (COCO标准):")
    print(f"    mAP50-95 (IoU 0.5-0.95): {box.map:.4f}  ⭐ 最全面的指标")
    print(f"    mAP50   (IoU 0.5):       {box.map50:.4f}  ⭐ 宽松标准")
    print(f"    mAP75   (IoU 0.75):      {box.map75:.4f}  ⭐ 严格标准")
    
    print(f"\n  📈 精确率与召回率:")
    print(f"    平均精确率 (mPrecision): {box.mp:.4f}")
    print(f"    平均召回率 (mRecall):    {box.mr:.4f}")
    f1 = 2 * box.mp * box.mr / (box.mp + box.mr) if (box.mp + box.mr) > 0 else 0
    print(f"    F1-Score:                  {f1:.4f}")
    
    # 4. 速度测试
    print(f"\n[4] 推理速度 (RTX 5060)")
    if hasattr(metrics, 'speed') and metrics.speed:
        pre = metrics.speed.get('preprocess', 0)
        inf = metrics.speed.get('inference', 0)
        post = metrics.speed.get('postprocess', 0)
        total = pre + inf + post
        print(f"  预处理时间:   {pre:.2f} ms/张")
        print(f"  推理时间:     {inf:.2f} ms/张")
        print(f"  后处理时间:   {post:.2f} ms/张")
        print(f"  总时间:       {total:.2f} ms/张")
        if total > 0:
            print(f"  理论FPS:      {1000/total:.1f} 帧/秒")
    else:
        print("  (速度信息不可用)")
    
    # 5. 从CSV读取训练历史（不用pandas）
    print(f"\n[5] 训练历史回顾")
    train_dir = Path(model_path).parent.parent
    results_csv = train_dir / 'results.csv'
    
    if results_csv.exists():
        try:
            with open(results_csv, 'r') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                if rows:
                    first = rows[0]
                    last = rows[-1]
                    
                    print(f"\n  训练轮数: {len(rows)} epochs")
                    print(f"\n  初始状态 (Epoch 1):")
                    print(f"    训练box损失: {float(first.get('train/box_loss', 0)):.4f}")
                    print(f"    训练cls损失: {float(first.get('train/cls_loss', 0)):.4f}")
                    
                    print(f"\n  最终状态 (Epoch {len(rows)}):")
                    print(f"    训练box损失: {float(last.get('train/box_loss', 0)):.4f}")
                    print(f"    训练cls损失: {float(last.get('train/cls_loss', 0)):.4f}")
                    print(f"    验证box损失: {float(last.get('val/box_loss', 0)):.4f}")
                    print(f"    验证cls损失: {float(last.get('val/cls_loss', 0)):.4f}")
                    print(f"    学习率:      {float(last.get('lr/pg0', 0)):.6f}")
                    print(f"    mAP50:       {float(last.get('metrics/mAP50(B)', 0)):.4f}")
                    print(f"    mAP50-95:    {float(last.get('metrics/mAP50-95(B)', 0)):.4f}")
        except Exception as e:
            print(f"  (无法读取CSV: {e})")
    else:
        print(f"  未找到训练日志: {results_csv}")
    
    # 6. 模型文件信息
    print(f"\n[6] 模型文件")
    model_file = Path(model_path)
    if model_file.exists():
        size_mb = model_file.stat().st_size / (1024**2)
        mtime = datetime.fromtimestamp(model_file.stat().st_mtime)
        print(f"  文件路径: {model_file}")
        print(f"  文件大小: {size_mb:.2f} MB")
        print(f"  修改时间: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 7. 总结
    print(f"\n" + "=" * 70)
    print("📋 总结")
    print("=" * 70)
    print(f"  ✅ 模型训练完成: 100 epochs")
    print(f"  ✅ 最佳mAP50-95:  {box.map:.4f}")
    print(f"  ✅ 模型已保存至: {model_path}")
    print(f"  ✅ 可直接用于推理")
    print("=" * 70)

if __name__ == '__main__':
    model_path = r'D:\QQFiles\ShoeDetectionTrain\runs\detect\runs\detect\shoe_detection_final2\weights\best.pt'
    print_model_info(model_path)