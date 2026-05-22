# 鞋子识别模型 (Shoes Recognition Model)

一个完整的图像分类项目，包含数据收集、数据清洗、模型训练以及部署和 API 集成。<br/>
最终应用可以识别 36 种不同类型的男鞋和女鞋，模型准确率达到 **89.6%**。<br/>

## 项目概述

本项目基于 **ResNet34** 模型进行迁移学习，使用 **fastai** 框架进行训练和数据处理，并通过 **Gradio** 实现了 Web 界面部署。用户可以上传鞋子图片，系统将自动识别鞋子的类型并返回预测结果。

## 项目结构

```
shoes-resnet-train/
├── Notebooks/                          # Jupyter Notebook 文件
│   ├── Data_prep_for_capstone2.ipynb   # 数据准备和预处理
│   ├── Train_and_clean_for_cap2.ipynb  # 模型训练和数据清洗
│   └── inference.ipynb                 # 模型推理测试
├── deployment/                         # 部署相关文件
│   ├── app.py                          # Gradio Web 应用主程序
│   ├── app.ipynb                       # Jupyter 版本的部署应用
│   ├── requirements.txt                # Python 依赖包列表
│   ├── shoes-recognizer-v4.pkl         # 训练好的模型文件
│   └── image-*.jpg                     # 示例测试图片
├── docs/                               # 文档目录
│   ├── _config.yml                     # 配置文件
│   ├── index.md                        # 文档首页
│   ├── shoe_recognizer.html            # HTML 页面
│   └── styles.css                      # 样式文件
└── README.md                           # 项目说明文档
```

## 支持的鞋子类型

本项目可以识别以下 36 种鞋子类型：

### 运动鞋类 (Athletic Shoes):
   1. Basketball shoes (篮球鞋)
   2. Ballet flats (芭蕾平底鞋)
   3. Climbing shoes (攀岩鞋)
   4. Golf shoes (高尔夫鞋)
   5. High-tops shoes (高帮鞋)
   6. Ice-skates shoes (溜冰鞋)
   7. Running shoes (跑鞋)
   8. Soccer shoes (足球鞋)

### 靴子类 (Boots):
   1. Army boots (军靴)
   2. Chelsea Boot (切尔西靴)
   3. Cowboy boots (牛仔靴)
   4. Hiking boots (登山靴)
   5. Knee high boots (及膝靴)
   6. Uggs (雪地靴)
   7. Wellington boots (雨靴)

### 休闲鞋类 (Casual Shoes):
   1. Chuck Taylor (匡威帆布鞋)
   2. Flip flop (人字拖)
   3. Old skool (Vans Old Skool)
   4. Sandal (凉鞋)
   5. Sneakers (运动休闲鞋)
   6. Moccasin (莫卡辛鞋)
   7. Mule shoes (穆勒鞋)

### 正装鞋类 (Dress Shoes):
   1. Brogues (布洛克鞋)
   2. Derby shoe (德比鞋)
   3. Dress shoe (正装鞋)
   4. Loafer (乐福鞋)
   5. Oxford shoe (牛津鞋)

### 女士高跟鞋类 (Women's Heels):
   1. Cone heels (锥形跟鞋)
   2. Court shoes (宫廷鞋)
   3. High heels (高跟鞋)
   4. Kitten heels (猫跟鞋)
   5. Laced booties (系带短靴)
   6. Lita shoe (Lita 鞋)
   7. Mary Jane platforms (玛丽珍厚底鞋)
   8. Platform heels (厚底高跟鞋)
   9. Wedges shoe (坡跟鞋)

## 技术栈

- **深度学习框架**: fastai (基于 PyTorch)
- **模型架构**: ResNet34 (预训练模型 + 迁移学习)
- **Web 框架**: Gradio
- **编程语言**: Python

## 训练过程

### 模型训练
- 使用 ResNet34 预训练模型进行迁移学习
- 初始训练 5 个 epoch，随后进行 4 次微调（每次 2 个 epoch）
- 最终模型准确率达到 **89.6%**

### 数据清洗
数据清洗是本项目最耗时的部分。由于训练数据通过网络爬取获得，存在以下问题：
- 包含大量噪声数据
- 存在动画、广告等无关图片
- 包含不相关的主题内容

**清洗方法**: 使用 fastai 库的 `ImageClassifierCleaner` 工具，在每次训练和微调后进行数据清洗，直到最后一次迭代完成。

## 快速开始

### 环境要求
- Python 3.7+
- fastai >= 2.7.12
- gradio >= 3.36.1

### 安装依赖

```bash
cd deployment
pip install -r requirements.txt
```

### 运行应用

```bash
cd deployment
python app.py
```

应用启动后，会自动打开 Web 界面，您可以：
1. 上传鞋子图片
2. 使用提供的示例图片进行测试
3. 查看模型预测结果（显示前 5 个最可能的类别及其概率）

### 使用 Jupyter Notebook

如果您希望使用 Jupyter Notebook 进行训练或推理：

```bash
jupyter notebook
```

然后打开 `Notebooks/` 目录下的相应 notebook 文件。

## 模型文件

训练好的模型保存在 `deployment/shoes-recognizer-v4.pkl`，这是一个 fastai 的 `Learner` 对象，可以直接使用 `load_learner()` 函数加载。

## 项目特点

1. **端到端流程**: 从数据收集到模型部署的完整机器学习流程
2. **数据质量保证**: 通过迭代式数据清洗确保训练数据质量
3. **易于使用**: 基于 Gradio 的 Web 界面，无需编程知识即可使用
4. **高准确率**: 89.6% 的分类准确率，能够满足实际应用需求
5. **多类别识别**: 支持 36 种不同类型的鞋子识别

## 未来改进方向

- [ ] 扩展更多鞋子类型
- [ ] 提高模型准确率
- [ ] 添加模型量化以减小模型体积
- [ ] 支持批量图片识别
- [ ] 添加 RESTful API 接口

## 许可证

本项目仅供学习和研究使用。

## 致谢

感谢 fastai 框架提供的强大工具和预训练模型支持。
