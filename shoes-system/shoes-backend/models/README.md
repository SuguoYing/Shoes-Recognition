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
│   └── shoes-recognizer-v4.pkl # 训练好的分类权重
├── yolo11n.pt                  # YOLOv11 Nano 预训练模型
├── yolov8n.pt                  # YOLOv8 Nano 预训练模型
└── best.pt                     # 通用检测模型（备用）
```
