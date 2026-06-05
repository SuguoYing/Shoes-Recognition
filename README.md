# 基于 YOLO 的鞋类识别和洗涤建议系统设计与开发

## 项目概述

本项目是一个**基于深度学习和计算机视觉技术的智能鞋类识别与洗护建议平台**，采用前后端分离架构，实现了从图片上传到 AI 识别再到专业洗护建议生成的完整业务流程。

**论文题目**：基于 YOLO 的鞋类识别和洗涤建议系统设计与开发

**技术定位**：
- 计算机视觉（CV）：目标检测、图像分类
- 自然语言处理（NLP）：大语言模型生成洗护建议
- 全栈开发：Vue 3 + FastAPI + MySQL
- 深度学习：YOLOv11 + ResNet + 大语言模型

---

## 技术栈

### 前端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue.js | 3.5.x | 渐进式 JavaScript 框架 |
| Vite | 8.x | 下一代构建工具 |
| Element Plus | 2.13.x | UI 组件库 |
| Pinia | 3.x | 状态管理 |
| Vue Router | 5.x | 路由管理 |
| Axios | 1.15.x | HTTP 客户端 |
| ECharts | 6.x | 数据可视化 |
| Marked | 18.x | Markdown 渲染 |

### 后端技术栈

| 技术 | 用途 |
|------|------|
| FastAPI | 高性能 Python Web 框架（异步支持） |
| SQLModel/SQLAlchemy | ORM 数据库操作 |
| MySQL 8.0+ | 关系型数据库 |
| Redis | 缓存与会话存储 |
| JWT (python-jose) | 身份认证 |
| PyTorch/Ultralytics | 深度学习模型推理 |
| OpenAI API | 大语言模型调用 |
| OpenCV/Pillow | 图像处理 |
| NumPy | 数值计算 |

### AI 模型技术栈

| 模型 | 用途 | 训练框架 |
|------|------|----------|
| YOLOv11 (shoe-detection) | 鞋子目标检测 | Ultralytics |
| YOLOv11 (shoe-brand-detection) | 品牌识别 | Ultralytics |
| ResNet (shoes-recognizer-v4) | 鞋类分类 | FastAI/PyTorch |
| GPT-4/DouBao API | 洗护建议生成 | OpenAI API |

---

### 用户端功能

1. **智能识别**
   - 上传鞋子照片，AI 自动识别类型、品牌、材质、颜色、脏污程度
   - 支持单图多鞋检测（一张图片可识别多只鞋子）
   - 实时显示检测进度（上传→检测→分类→分析→建议）

2. **补充信息**
   - 支持用户手动补充材质、脏污程度等辅助信息
   - 提高 AI 识别准确度
   - 形成人机协同优化机制

3. **结果校正**
   - 用户可对 AI 识别结果进行纠正
   -


## AI 模型架构与训练

### 1. 鞋子检测模型（YOLOv11）

**模型路径**：`shoes-yolo-train/ShoeDetectionTrain/`

**训练配置**：
```python
# 训练参数
imgsz = 640          # 输入图像尺寸
batch_size = 8       # 批次大小
epochs = 150         # 训练轮数
device = 'cuda'      # GPU 训练
mixup = 0.1          # 数据增强
workers = 2          # 数据加载线程数
```

**数据集**：
- 来源：shoe-walking.v1i.yolov11
- 格式：YOLOv11 标注格式
- 包含：鞋子边界框标注

**功能**：
- 检测图片中的鞋子位置
- 输出边界框（bounding box）
- 支持多只鞋子同时检测

### 2. 品牌识别模型（YOLOv11）

**模型路径**：`shoes-yolo-train/ShoeBrandDetection/`

**训练配置**：
```python
# 训练参数
imgsz = 640
batch_size = 8
epochs = 150
mixup = 0.1
degrees = 20         # 旋转角度
translate = 0.15     # 平移
scale = 0.6          # 缩放
fliplr = 0.5         # 水平翻转
```

**数据集**：
- 来源：Shoe-brand-detection.v1i.yolov11
- 品牌类别：adidas, anta, erke, kappa, lining, nb, nike, puma, xtep
- 格式：YOLOv11 标注格式

**功能**：
- 识别鞋子品牌
- 输出品牌名称及置信度
- 支持 10 个常见运动品牌

### 3. 类别分类模型（ResNet）

**模型路径**：`models/shoe-type-detection/shoes-recognizer-v4.pkl`

**训练框架**：FastAI / PyTorch

**功能**：
- 识别鞋子类型（运动鞋、休闲鞋、皮鞋等）
- 输出类别及置信度
- 细粒度图像分类

### 4. 图像分析模块（传统 CV）

**技术栈**：OpenCV + NumPy + Pillow

**功能**：
- **颜色分析**：提取主导颜色、生成颜色调色板
- **脏污程度分析**：检测污渍区域、评估脏污等级
- **材质分析**：基于图像纹理特征分析材质

### 5. 大语言模型建议生成

**API**：OpenAI API / 豆包 API

**功能**：
- 根据鞋子特征生成个性化洗涤建议
- 包含洗涤方式、注意事项、保养建议
- 输出 Markdown 格式文本

**处理流程**：
```
图片输入 → YOLO 检测 → 裁剪鞋子区域
                    ↓
        ┌───────────┴───────────┐
        ↓           ↓           ↓
    品牌识别    类别分类    图像分析
        ↓           ↓           ↓
        └───────────┬───────────┘
                    ↓
            整合特征向量
                    ↓
            调用大模型 API
                    ↓
        生成洗涤建议和保养方案
```

---

## 数据库设计

采用**10 张核心表**的精心设计：

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| users | 用户基础信息与认证 | user_id, username, email, role, is_active |
| images | 统一存储原图、裁剪图、缩略图 | image_id, original_url, cropped_url, thumbnail_url |
| detection_tasks | 检测任务主表，记录完整流程 | task_id, user_id, status, processing_time |
| shoe_instances | 检测到的每只鞋子的详细信息 | instance_id, task_id, bbox, brand, category |
| model_inferences | 多模型并行推理结果存储 | inference_id, instance_id, model_type, result |
| llm_suggestions | 大模型生成的建议内容 | suggestion_id, instance_id, washing_content, care_content |
| user_supplements | 用户补充信息（材质、脏污程度等） | supplement_id, instance_id, material, dirt_level |
| user_corrections | 用户纠正记录，用于模型优化 | correction_id, instance_id, original_value, corrected_value |
| user_favorites | 用户收藏记录 | favorite_id, user_id, instance_id, notes |
| model_registry | AI 模型注册表 | model_id, model_name, model_path, is_default |

**设计特点**：
- 支持单图多鞋检测（一张图片可识别多只鞋子）
- 记录多模型并行推理结果，支持模型效果追溯
- 存储大模型完整交互上下文
- 支持用户纠正与反馈闭环
- 外键约束保证数据完整性

---

---

## 项目结构

```
ShoesRecognition/
├── shoe-recognition/          # 前端项目（Vue 3）
│   ├── src/
│   │   ├── api/              # API 接口层
│   │   │   ├── index.js      # API 统一导出
│   │   │   ├── recognition.js # 识别相关接口
│   │   │   ├── user.js       # 用户相关接口
│   │   │   ├── advice.js     # 建议相关接口
│   │   │   └── admin.js      # 管理后台接口
│   │   ├── components/       # 公共组件
│   │   │   └── common/       # 通用组件（Header, Footer）
│   │   ├── router/           # 路由配置
│   │   │   └── index.js      # 路由守卫、权限控制
│   │   ├── stores/           # Pinia 状态管理
│   │   │   ├── user.js       # 用户状态
│   │   │   └── recognition.js # 识别状态
│   │   ├── views/            # 页面组件
│   │   │   ├── Layout.vue    # 主布局
│   │   │   ├── Home.vue      # 首页
│   │   │   ├── Login.vue     # 登录页
│   │   │   ├── Register.vue  # 注册页
│   │   │   ├── Upload.vue    # 上传识别页
│   │   │   ├── Result.vue    # 识别结果页
│   │   │   ├── Advice.vue    # 建议详情页
│   │   │   ├── User.vue      # 个人中心
│   │   │   └── admin/        # 管理后台页面
│   │   │       ├── Dashboard.vue  # 数据看板
│   │   │       ├── Users.vue      # 用户管理
│   │   │       ├── Tasks.vue      # 任务管理
│   │   │       ├── Models.vue     # 模型管理
│   │   │       └── Suggestions.vue # 建议管理
│   │   ├── styles/           # 样式文件
│   │   │   ├── main.css      # 全局样式
│   │   │   └── variables.css # CSS 变量
│   │   ├── utils/            # 工具函数
│   │   │   └── request.js    # Axios 封装
│   │   ├── App.vue           # 根组件
│   │   └── main.js           # 入口文件
│   ├── public/               # 静态资源
│   ├── package.json          # 依赖配置
│   └── vite.config.js        # Vite 配置
│
├── shoes-backend/            # 后端项目（FastAPI）
│   ├── app/
│   │   ├── main.py           # FastAPI 入口
│   │   ├── config.py         # 全局配置
│   │   ├── database.py       # 数据库连接
│   │   ├── dependencies.py   # 依赖注入（认证、权限）
│   │   ├── models/           # 数据模型（10 张表）
│   │   │   ├── user.py       # 用户模型
│   │   │   ├── image.py      # 图片模型
│   │   │   ├── detection_task.py # 检测任务模型
│   │   │   ├── shoe_instance.py  # 鞋子实例模型
│   │   │   ├── model_inference.py # 模型推理结果
│   │   │   ├── llm_suggestion.py  # LLM 建议模型
│   │   │   ├── user_supplement.py # 用户补充信息
│   │   │   ├── user_correction.py # 用户纠正记录
│   │   │   ├── user_favorite.py   # 用户收藏
│   │   │   └── model_registry.py  # 模型注册
│   │   ├── routers/          # API 路由
│   │   │   ├── auth.py       # 认证路由（登录/注册）
│   │   │   ├── detection.py  # 检测路由（上传/识别）
│   │   │   ├── advice.py     # 建议路由
│   │   │   ├── user.py       # 用户信息路由
│   │   │   ├── user_manage.py # 用户管理路由（后台）
│   │   │   ├── statistics.py # 统计路由
│   │   │   ├── tasks.py      # 任务管理路由
│   │   │   ├── models.py     # 模型管理路由
│   │   │   ├── suggestions.py # 建议管理路由
│   │   │   ├── config.py     # 配置路由
│   │   │   └── admin.py      # 后台管理主路由
│   │   ├── schemas/          # Pydantic 模型
│   │   │   ├── user.py       # 用户相关 Schema
│   │   │   ├── recognition.py # 识别相关 Schema
│   │   │   └── common.py     # 通用响应 Schema
│   │   ├── services/         # 业务逻辑层
│   │   │   ├── shoe_analysis_service.py # AI 核心服务
│   │   │   └── openai_service.py        # 大模型调用服务
│   │   └── core/             # 核心模块
│   │       ├── security.py   # 安全工具（密码哈希、JWT）
│   │       ├── exceptions.py # 自定义异常
│   │       └── logging_config.py # 日志配置
│   ├── models/               # AI 模型文件（运行时）
│   │   ├── shoe-detection/   # 鞋子检测模型
│   │   ├── shoe-brand-detection/ # 品牌识别模型
│   │   └── shoe-type-detection/  # 类别分类模型
│   ├── scripts/              # 工具脚本
│   │   ├── init_database.py  # 数据库初始化
│   │   ├── manage.py         # 管理脚本
│   │   └── download_model.py # 模型下载
│   ├── tests/                # 测试用例
│   │   ├── test_shoe_detection.py # 检测测试
│   │   ├── test_brand_detection.py # 品牌测试
│   │   ├── test_end_to_end.py      # 端到端测试
│   │   └── output/           # 测试输出
│   ├── requirements.txt      # Python 依赖
│   └── start.py              # 启动脚本
│
├── shoes-yolo-train/         # YOLO 模型训练项目
│   ├── ShoeDetectionTrain/   # 鞋子检测训练
│   │   ├── train_yolo11.py   # 训练脚本
│   │   ├── plot_detection_results.py # 结果可视化
│   │   ├── model_evaluation.py # 模型评估
│   │   └── shoe-walking.v1i.yolov11/ # 数据集
│   │       ├── data.yaml     # 数据配置
│   │       ├── train/        # 训练集
│   │       └── valid/        # 验证集
│   ├── ShoeBrandDetection/   # 品牌识别训练
│   │   ├── train_yolo11.py   # 训练脚本
│   │   ├── plot_training_results.py # 训练可视化
│   │   └── Shoe-brand-detection.v1i.yolov11/ # 数据集
│   └── .gitignore            # Git 忽略文件
│
├── DataAssets/               # 数据资产
│   └── FlickrSportLogos-10-master/ # 品牌 Logo 数据集
│
├── README.md                 # 项目说明
├── 毕业设计.docx             # 毕业论文
└── 记录册.md                 # 指导记录
```

---


## 快速启动

### 环境要求

- **前端**：Node.js 18+, npm 9+
- **后端**：Python 3.9+, CUDA 11.8+（可选，用于 GPU 加速）
- **数据库**：MySQL 8.0+
- **缓存**：Redis 6.0+（可选）

### 前端启动

```bash
cd shoe-recognition
npm install
npm run dev
```

访问：http://localhost:5173

### 后端启动

```bash
cd shoes-backend
pip install -r requirements.txt
python start.py
```

访问 API 文档：http://localhost:8000/docs

### 数据库初始化

```bash
# 创建数据库
mysql -u root -p < scripts/init_database.sql

# 运行初始化脚本
python scripts/init_db.py
```

### 模型训练（可选）

```bash
# 鞋子检测模型训练
cd shoes-yolo-train/ShoeDetectionTrain
python train_yolo11.py

# 品牌识别模型训练
cd shoes-yolo-train/ShoeBrandDetection
python train_yolo11.py
```

---

## API 接口文档

启动后端服务后，访问：http://localhost:8000/docs

### 核心接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/auth/login | POST | 用户登录 |
| /api/auth/register | POST | 用户注册 |
| /api/detection/upload | POST | 上传图片并识别 |
| /api/detection/{task_id} | GET | 查询任务状态 |
| /api/advice/{instance_id} | GET | 获取洗涤建议 |
| /api/user/favorites | GET | 获取收藏列表 |
| /api/admin/users | GET | 获取用户列表（管理员） |
| /api/admin/statistics/overview | GET | 获取统计数据（管理员） |

---

## 许可证

本项目仅供学术研究和毕业设计使用。

---

## 致谢

感谢指导老师的悉心指导，感谢项目组成员的大力支持。
