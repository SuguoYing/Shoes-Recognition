# AI 模型存放目录

此目录用于存放鞋子识别相关的 AI 模型文件。

## 目录结构

```
models/
├── README.md                    # 本说明文件
├── shoe-detection/              # 鞋子检测模型（YOLO）
│   └── best.pt                 # 训练好的检测权重
├── shoe-brand-detection/        # 品牌检测模型（YOLO）
│   └── best.pt                 # 训练好的品牌识别权重
├── shoe-type-detection/         # 类别分类模型（ResNet）
│   └── shoes-recognizer-v4.pth # 训练好的分类权重
├── yolo11n.pt                  # YOLOv11 Nano 预训练模型
├── yolov8n.pt                  # YOLOv8 Nano 预训练模型
└── best.pt                     # 通用检测模型（备用）
```

## 模型说明

### 1. 鞋子检测模型 (shoe-detection)

用于检测图片中的鞋子位置并切割。

- **路径**: `models/shoe-detection/best.pt`
- **类型**: YOLO 目标检测模型
- **功能**: 检测图片中的鞋子，返回边界框坐标
- **训练**: 使用自定义鞋子数据集训练

### 2. 品牌检测模型 (shoe-brand-detection)

用于识别切割后鞋子图片的品牌。

- **路径**: `models/shoe-brand-detection/best.pt`
- **类型**: YOLO 分类/检测模型
- **功能**: 识别鞋子品牌（Nike, Adidas, New Balance 等）
- **支持品牌**: Nike, Adidas, New Balance, Puma, Reebok, Converse, Vans, Asics, Fila, Li-Ning

### 3. 类别分类模型 (shoe-type-detection)

用于分类鞋子的类型。

- **路径**: `models/shoe-type-detection/shoes-recognizer-v4.pth`
- **类型**: ResNet50 分类模型
- **功能**: 分类鞋子类型
- **支持类型**: 运动鞋, 休闲鞋, 正装鞋, 靴子, 凉鞋, 拖鞋, 帆布鞋, 皮鞋, 高跟鞋, 其他

## 模型导入步骤

### 步骤 1: 准备模型文件

将训练好的模型权重文件复制到对应目录：

```powershell
# 鞋子检测模型
copy <你的检测模型路径>\best.pt models\shoe-detection\best.pt

# 品牌检测模型
copy <你的品牌模型路径>\best.pt models\shoe-brand-detection\best.pt
```

### 步骤 2: 验证模型加载

启动服务后，查看控制台输出确认模型加载成功：

```
🔄 正在加载分析模型...
✅ 检测模型加载成功: d:\...\models\shoe-detection\best.pt
✅ 品牌模型加载成功: d:\...\models\shoe-brand-detection\best.pt
✅ 类别模型加载成功: d:\...\models\shoe-type-detection\shoes-recognizer-v4.pth
🎉 模型加载完成!
```

## 处理流程

```
图片输入
    ↓
[鞋子检测模型] → 检测鞋子位置 → 切割鞋子区域
    ↓
[品牌检测模型] → 识别品牌
    ↓
[类别分类模型] → 分类鞋型
    ↓
[图像分析] → 颜色分析、脏污检测
    ↓
[大模型API] → 生成洗护建议
    ↓
返回完整分析结果
```

## 模型训练指南

### 训练鞋子检测模型

```python
from ultralytics import YOLO

# 加载预训练模型
model = YOLO('yolo11n.pt')

# 训练自定义数据集
model.train(
    data='shoe_detection.yaml',  # 数据集配置文件
    epochs=100,
    imgsz=640,
    batch=16
)

# 导出模型
model.export(format='onnx')
```

### 训练品牌检测模型

```python
from ultralytics import YOLO

model = YOLO('yolo11n.pt')
model.train(
    data='brand_detection.yaml',
    epochs=100,
    imgsz=640
)
```

## 注意事项

1. **模型文件较大**: 建议添加到 `.gitignore`，不提交到版本控制
2. **首次运行**: 如果模型文件不存在，服务会提示警告但不会崩溃
3. **GPU 加速**: 如果有 CUDA GPU，模型会自动使用 GPU 加速
4. **内存要求**: 建议至少 8GB RAM，GPU 推理需要 4GB+ 显存

## 相关链接

- [YOLOv11 官方文档](https://docs.ultralytics.com/models/yolo11/)
- [Ultralytics GitHub](https://github.com/ultralytics/ultralytics)
- [PyTorch 文档](https://pytorch.org/docs/)
