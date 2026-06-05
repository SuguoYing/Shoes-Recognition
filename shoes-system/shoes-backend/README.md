# 智能鞋类识别系统 - 后端服务

基于 FastAPI 和 AI 模型的智能鞋类识别与洗护建议平台后端服务。

## 功能特性

- **AI 鞋类识别**：使用 YOLOv11 进行目标检测，识别鞋子位置
- **多维度属性识别**：鞋型分类、品牌识别、材质识别、颜色识别
- **脏污程度评估**：自动评估鞋子脏污程度
- **智能洗护建议**：基于 LLM 生成个性化洗涤方案和保养建议
- **用户管理**：完整的用户认证、授权、资料管理
- **检测历史**：保存用户检测记录，支持收藏和反馈
- **后台管理**：数据统计、模型管理、用户管理、任务管理

## 技术栈

- **Web 框架**: FastAPI 0.110.0
- **数据库**: MySQL + SQLAlchemy 2.0 (异步)
- **AI 模型**:
  - YOLOv11 (ultralytics) - 目标检测
  - fastai - 鞋型分类
  - 自定义品牌识别模型
  - 豆包/ OpenAI LLM - 洗护建议生成
- **认证**: JWT (PyJWT + python-jose)
- **部署**: Uvicorn + Gunicorn

## 项目结构

```
shoes-backend/
├── app/                      # 主应用目录
│   ├── core/                 # 核心模块
│   │   ├── exceptions.py     # 自定义异常
│   │   ├── logging_config.py # 日志配置
│   │   └── security.py       # 安全工具（密码哈希、JWT）
│   ├── models/               # 数据库模型
│   │   ├── user.py           # 用户模型
│   │   ├── detection_task.py # 检测任务模型
│   │   ├── shoe_instance.py  # 鞋实例模型
│   │   ├── image.py          # 图片模型
│   │   ├── llm_suggestion.py # LLM建议模型
│   │   ├── model_inference.py# 模型推理记录
│   │   ├── model_registry.py # 模型注册表
│   │   ├── user_favorite.py  # 用户收藏
│   │   ├── user_correction.py# 用户纠正
│   │   └── user_supplement.py# 用户补充信息
│   ├── routers/              # API 路由
│   │   ├── auth.py           # 认证路由
│   │   ├── user.py           # 用户路由
│   │   ├── detection.py      # 检测任务路由
│   │   ├── image.py          # 图片资源路由
│   │   ├── advice.py         # 洗涤建议路由
│   │   ├── admin.py          # 后台管理路由聚合
│   │   ├── models.py         # 模型管理
│   │   ├── statistics.py     # 数据统计
│   │   ├── tasks.py          # 任务管理
│   │   ├── user_manage.py    # 用户管理
│   │   ├── suggestions.py    # 建议管理
│   │   └── config.py         # 系统配置
│   ├── schemas/              # Pydantic 模型
│   │   ├── user.py           # 用户相关模型
│   │   ├── recognition.py    # 识别相关模型
│   │   └── common.py         # 通用响应模型
│   ├── services/             # 业务服务层
│   │   ├── shoe_analysis_service.py  # 鞋子分析服务
│   │   ├── shoe_classification_service.py # 分类服务
│   │   ├── yolo_service.py   # YOLO检测服务
│   │   └── openai_service.py # LLM服务
│   ├── config.py             # 全局配置
│   ├── database.py           # 数据库连接
│   ├── dependencies.py       # 依赖注入
│   ├── main.py               # 应用入口
│   └── routers/__init__.py   # 路由聚合
├── models/                   # AI 模型文件
│   ├── shoe-detection/       # YOLO 检测模型
│   ├── shoe-brand-detection/ # 品牌检测模型
│   └── shoe-type-detection/  # 鞋型分类模型
├── scripts/                  # 脚本工具
│   ├── init_database.py      # 数据库初始化
│   └── manage.py             # 管理脚本
├── tests/                    # 测试用例
├── uploads/                  # 上传文件存储
├── requirements.txt          # 依赖列表
├── start.py                  # 启动脚本
└── .env                      # 环境变量配置
```

## 快速开始

### 环境要求

- Python 3.11+
- MySQL 8.0+
- CUDA (可选，用于GPU加速)

### 安装依赖

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 配置环境变量

创建 `.env` 文件：

```env
# 应用配置
APP_NAME=智能鞋类识别系统
APP_VERSION=1.0.0
DEBUG=false
ENVIRONMENT=development

# 服务器配置
HOST=0.0.0.0
PORT=8000
WORKERS=4

# 安全配置
SECRET_KEY=your-super-secret-key-at-least-32-characters-long
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# 数据库配置
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/shoe_recognition
DATABASE_POOL_SIZE=20

# CORS配置
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# LLM配置 (豆包/OpenAI)
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
OPENAI_MODEL=doubao-seed-2-0-lite-260215
```

### 初始化数据库

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE shoe_recognition CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 初始化表结构
python scripts/init_database.py
```

### 启动服务

```bash
# 开发模式（热重载）
python start.py

# 或直接使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

服务启动后访问：
- API 文档: http://localhost:8000/docs
- 备用文档: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## API 接口概览

### 认证模块 (`/api/auth`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/register` | 用户注册 |
| POST | `/login` | 用户登录 |
| POST | `/logout` | 用户登出 |
| POST | `/refresh` | 刷新 Token |
| GET | `/me` | 获取当前用户信息 |
| PUT | `/password` | 修改密码 |
| POST | `/password/reset` | 重置密码 |

### 用户模块 (`/api/users`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/profile` | 获取用户资料 |
| PUT | `/profile` | 更新用户资料 |
| POST | `/avatar` | 上传头像 |
| GET | `/history` | 获取检测历史 |
| POST | `/favorites` | 添加收藏 |
| GET | `/favorites` | 获取收藏列表 |
| DELETE | `/favorites/{id}` | 取消收藏 |
| PUT | `/favorites/{id}` | 更新收藏备注 |

### 检测模块 (`/api/detection`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/tasks` | 提交检测任务 |
| GET | `/tasks/{id}/status` | 查询任务状态 |
| GET | `/tasks/{id}/results` | 获取检测结果 |
| GET | `/instances/{id}/model-details` | 获取模型推理详情 |
| DELETE | `/tasks/{id}` | 取消任务 |
| POST | `/tasks/{id}/feedback` | 提交反馈 |
| POST | `/instances/{id}/corrections` | 纠正识别结果 |

### 图片模块 (`/api/images`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/{image_id}` | 获取原图 |
| GET | `/crop/{instance_id}` | 获取裁剪图 |
| DELETE | `/{image_id}` | 删除图片 |
| GET | `/avatar/{filename}` | 获取头像 |

### 洗涤建议模块 (`/api/advice`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/plan/{plan_id}` | 获取洗涤方案详情 |

### 后台管理模块 (`/api/admin`)

#### 模型管理 (`/admin/models`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `` | 获取模型列表 |
| POST | `` | 上传新模型 |
| PUT | `/{id}/default` | 切换默认模型 |
| GET | `/{type}/accuracy` | 获取准确率统计 |
| PUT | `/{id}` | 更新模型信息 |
| DELETE | `/{id}` | 删除模型 |

#### 数据统计 (`/admin/statistics`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `` | 系统概览 |
| GET | `/trends` | 检测趋势 |

#### 任务管理 (`/admin/tasks`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `` | 获取所有任务 |
| GET | `/{id}` | 获取任务详情 |

#### 用户管理 (`/admin/users`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `` | 获取用户列表 |
| GET | `/{id}` | 获取用户详情 |
| PUT | `/{id}/status` | 更新用户状态 |
| PUT | `/{id}/role` | 更新用户角色 |
| DELETE | `/{id}` | 删除用户 |

详细 API 文档请参考 [API接口设计文档.md](./API接口设计文档.md)

## AI 模型说明

### 目标检测 (YOLOv11)

- **模型**: YOLOv11n 微调版本
- **功能**: 检测图片中鞋子的位置和数量
- **输出**: 边界框坐标 (bbox) 和置信度

### 鞋型分类

- **模型**: fastai 训练的分类器
- **类别**: 运动鞋、休闲鞋、皮鞋、靴子、凉鞋等
- **模型文件**: `models/shoe-type-detection/shoes-recognizer-v4.pkl`

### 品牌识别

- **模型**: 自定义品牌检测模型
- **支持品牌**: Nike, Adidas, Puma, New Balance, Converse 等
- **模型文件**: `models/shoe-brand-detection/best.pt`

### 洗护建议生成 (LLM)

- **模型**: 豆包 Seed 2.0 Lite / OpenAI GPT
- **功能**: 根据鞋子属性生成个性化洗涤方案
- **输出**: Markdown 格式的洗涤步骤和保养建议

---

## 核心服务详解

### 智能鞋子分析服务 (`shoe_analysis_service.py`)

这是整个系统的核心 AI 分析引擎，整合多个模型和传统图像处理方法，提供全面的鞋子分析能力。

#### 整体处理流程

```
用户上传图片
    ↓
[YOLO 检测] → 定位鞋子位置 → 裁剪出鞋子区域
    ↓
并行分析（异步执行）:
    ├── [品牌识别] → 识别品牌 (YOLO)
    ├── [类别分类] → 鞋型分类 (fastai/ResNet)
    ├── [颜色分析] → 主色调识别 (K-means聚类)
    ├── [脏污分析] → 脏污程度评估 (HSV色彩空间)
    └── [材质分析] → 材质识别 (纹理特征分析)
    ↓
[LLM 建议生成] → 生成个性化洗涤保养方案
    ↓
返回完整分析结果
```

#### 核心类说明

##### 1. 数据类 (Dataclasses)

```python
@dataclass
class ShoeDetection:
    """鞋子检测结果"""
    bbox: Dict[str, float]      # 边界框 {x1, y1, x2, y2, width, height}
    confidence: float           # 检测置信度
    cropped_image: np.ndarray   # 切割后的图片

@dataclass
class BrandDetection:
    """品牌检测结果"""
    brand: str                  # 识别品牌
    confidence: float           # 置信度
    all_brands: Dict[str, float]  # 所有品牌可能性

@dataclass
class CategoryDetection:
    """类别检测结果"""
    category: str               # 鞋型类别
    confidence: float           # 置信度
    all_categories: Dict[str, float]  # 所有类别可能性

@dataclass
class ColorAnalysis:
    """颜色分析结果"""
    dominant_colors: List[Tuple[str, float]]  # [(颜色名, 占比), ...]
    primary_color: str          # 主色调
    color_palette: List[Tuple[int, int, int]]  # RGB值列表

@dataclass
class DirtAnalysis:
    """脏污分析结果"""
    dirt_level: str             # 'clean', 'light', 'moderate', 'heavy'
    dirt_score: float           # 0-1 脏污评分
    dirt_areas: List[Dict]      # 脏污区域列表
    has_stains: bool            # 是否有明显污渍

@dataclass
class MaterialAnalysis:
    """材质分析结果"""
    material: str               # 主要材质
    confidence: float           # 置信度
    all_materials: Dict[str, float]  # 所有材质可能性

@dataclass
class ShoeAnalysisResult:
    """完整的鞋子分析结果"""
    detection: ShoeDetection
    brand: BrandDetection
    category: CategoryDetection
    colors: ColorAnalysis
    dirt: DirtAnalysis
    material: MaterialAnalysis
    condition: str              # 整体状况评估
    washing_recommendation: str # 洗涤建议
    care_recommendation: str    # 保养建议
```

#### 模型加载与初始化

```python
class ShoeAnalysisService:
    """单例模式 - 确保只有一个服务实例"""
    
    # 模型路径配置
    DETECTION_MODEL_PATH = BASE_DIR / "models" / "shoe-detection" / "best.pt"
    BRAND_MODEL_PATH = BASE_DIR / "models" / "shoe-brand-detection" / "best.pt"
    CATEGORY_MODEL_PATH = BASE_DIR / "models" / "shoe-type-detection" / "shoes-recognizer-v4.pkl"
    
    # 品牌映射（YOLO输出 → 中文显示）
    brand_name_map = {
        'adidas': 'Adidas',
        'anta': 'Anta',
        'anta_0_00065': '361°',
        'erke': 'Erke (鸿星尔克)',
        'kappa': 'Kappa',
        'lining': 'Li-Ning (李宁)',
        'nb': 'New Balance',
        'nike': 'Nike',
        'puma': 'Puma',
        'xtep': 'Xtep (特步)'
    }
```

#### 核心分析方法详解

##### 1. 鞋子检测 (`_detect_shoes`)

使用 YOLOv11 模型检测图片中的鞋子位置：

```python
async def _detect_shoes(self, image_path: str, confidence_threshold: float) -> List[ShoeDetection]:
    # 1. 读取图片
    image = cv2.imread(image_path)
    
    # 2. 运行 YOLO 检测
    results = self.detection_model(image, conf=confidence_threshold)
    
    # 3. 解析检测结果
    for result in results:
        boxes = result.boxes.xyxy.cpu().numpy()      # 边界框坐标
        confidences = result.boxes.conf.cpu().numpy() # 置信度
        
        for box, conf in zip(boxes, confidences):
            x1, y1, x2, y2 = map(int, box)
            # 裁剪鞋子区域
            cropped = image[y1:y2, x1:x2]
            
            detection = ShoeDetection(
                bbox={'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2, 
                      'width': x2-x1, 'height': y2-y1},
                confidence=float(conf),
                cropped_image=cropped
            )
```

##### 2. 品牌识别 (`_detect_brand`)

使用 YOLO 模型识别鞋子品牌：

```python
async def _detect_brand(self, cropped_image: np.ndarray) -> BrandDetection:
    # 运行品牌检测模型
    results = self.brand_model(temp_path)
    
    # 解析结果，获取最佳品牌和所有候选
    best_brand = "未知"
    best_conf = 0.0
    all_brands = {}
    
    for result in results:
        for box in result.boxes:
            conf = float(box.conf.cpu().numpy()[0])
            cls_id = int(box.cls.cpu().numpy()[0])
            raw_brand = result.names.get(cls_id, f"品牌{cls_id}")
            brand_name = self.brand_name_map.get(raw_brand.lower(), raw_brand)
            all_brands[brand_name] = conf
            
            if conf > best_conf:
                best_conf = conf
                best_brand = brand_name
```

##### 3. 鞋型分类 (`_classify_category`)

支持两种分类方式：

**方式一：fastai 模型（推荐）**
```python
async def _classify_category_fastai(self, cropped_image: np.ndarray) -> CategoryDetection:
    # 使用 fastai 的 predict 方法
    category, idx, probs = self.category_model.predict(temp_path)
    confidence = float(probs[idx])
    
    # 获取所有类别的概率分布
    vocab = self.category_model.dls.vocab
    all_categories = {str(vocab[i]): float(probs[i]) for i in range(len(probs))}
```

**方式二：PyTorch ResNet 模型**
```python
async def _classify_category_pytorch(self, cropped_image: np.ndarray) -> CategoryDetection:
    # 图片预处理
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    # 模型推理
    with torch.no_grad():
        outputs = self.category_model(input_tensor)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
```

##### 4. 颜色分析 (`_analyze_colors`)

使用 K-means 聚类算法识别主色调：

```python
async def _analyze_colors(self, cropped_image: np.ndarray) -> ColorAnalysis:
    # 转换到 RGB
    rgb_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2RGB)
    pixels = rgb_image.reshape(-1, 3)
    
    # K-means 聚类找出主要颜色（5个聚类中心）
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    # 计算每种颜色的占比
    colors = kmeans.cluster_centers_.astype(int)
    labels = kmeans.labels_
    color_counts = Counter(labels)
    
    # 颜色名称映射（RGB → 中文颜色名）
    def get_color_name(rgb):
        r, g, b = rgb
        if r > 200 and g > 200 and b > 200: return "白色"
        elif r < 50 and g < 50 and b < 50: return "黑色"
        elif r > 150 and g < 100 and b < 100: return "红色"
        # ... 更多颜色映射
```

##### 5. 脏污分析 (`_analyze_dirt`)

基于 HSV 色彩空间的脏污检测：

```python
async def _analyze_dirt(self, cropped_image: np.ndarray) -> DirtAnalysis:
    # 转换到 HSV 色彩空间
    hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)
    
    # 定义脏污颜色范围
    # 褐色范围（泥土、灰尘）
    lower_brown = np.array([10, 50, 50])
    upper_brown = np.array([30, 255, 200])
    
    # 灰色/黑色范围
    lower_gray = np.array([0, 0, 0])
    upper_gray = np.array([180, 50, 150])
    
    # 创建掩码并合并
    mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)
    mask_gray = cv2.inRange(hsv, lower_gray, upper_gray)
    mask = cv2.bitwise_or(mask_brown, mask_gray)
    
    # 形态学操作去除噪点
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    
    # 计算脏污比例
    dirt_pixels = np.sum(mask > 0)
    total_pixels = mask.size
    dirt_ratio = dirt_pixels / total_pixels
    
    # 判断脏污程度
    if dirt_ratio < 0.05:     dirt_level = "clean"      # 干净
    elif dirt_ratio < 0.15:   dirt_level = "light"      # 轻微
    elif dirt_ratio < 0.30:   dirt_level = "moderate"   # 中度
    else:                     dirt_level = "heavy"      # 重度
    
    # 查找脏污区域（轮廓检测）
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        if cv2.contourArea(cnt) > 100:  # 过滤小噪点
            x, y, w, h = cv2.boundingRect(cnt)
            dirt_areas.append({'x': x, 'y': y, 'width': w, 'height': h, 'area': area})
```

##### 6. 材质分析 (`_analyze_material`)

基于传统图像处理方法的材质识别：

```python
async def _analyze_material(self, cropped_image: np.ndarray) -> MaterialAnalysis:
    gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)
    
    # 计算5种纹理特征
    texture_score = self._calculate_texture_score(gray)       # 纹理复杂度
    gloss_score = self._calculate_gloss_score(image, gray)    # 光泽度
    roughness_score = self._calculate_roughness_score(gray)   # 粗糙度
    weave_score = self._calculate_weave_score(gray)           # 编织纹理
    smoothness_score = self._calculate_smoothness_score(gray) # 光滑度
    
    # 材质特征映射（预定义各材质的理想特征值）
    materials = {
        "网面/织物": {"texture": 0.8, "gloss": 0.2, "roughness": 0.6, "weave": 0.9, "smoothness": 0.2},
        "皮革": {"texture": 0.3, "gloss": 0.7, "roughness": 0.2, "weave": 0.1, "smoothness": 0.8},
        "合成革/PU": {"texture": 0.2, "gloss": 0.8, "roughness": 0.1, "weave": 0.0, "smoothness": 0.9},
        "帆布": {"texture": 0.9, "gloss": 0.1, "roughness": 0.7, "weave": 0.95, "smoothness": 0.1},
        "麂皮/绒面": {"texture": 0.7, "gloss": 0.1, "roughness": 0.8, "weave": 0.3, "smoothness": 0.3},
        "橡胶": {"texture": 0.1, "gloss": 0.4, "roughness": 0.3, "weave": 0.0, "smoothness": 0.6}
    }
    
    # 计算每种材质的匹配度（欧氏距离）
    for material, features in materials.items():
        total_diff = (abs(texture_score - features["texture"]) +
                     abs(gloss_score - features["gloss"]) +
                     abs(roughness_score - features["roughness"]) +
                     abs(weave_score - features["weave"]) +
                     abs(smoothness_score - features["smoothness"])) / 5
        match_score = max(0, 1 - total_diff)
        material_scores[material] = match_score
```

**特征计算方法**：

```python
def _calculate_texture_score(self, gray: np.ndarray) -> float:
    """纹理复杂度：使用标准差衡量"""
    std_dev = np.std(gray)
    return min(std_dev / 80.0, 1.0)

def _calculate_gloss_score(self, image: np.ndarray, gray: np.ndarray) -> float:
    """光泽度：基于高光区域比例和饱和度"""
    bright_pixels = np.sum(gray > 200)  # 高光像素
    gloss_ratio = bright_pixels / gray.size
    # 光泽材质通常饱和度较低
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    avg_saturation = np.mean(hsv[:, :, 1]) / 255.0
    return min(gloss_ratio * (1 - avg_saturation * 0.5) * 3, 1.0)

def _calculate_roughness_score(self, gray: np.ndarray) -> float:
    """粗糙度：使用拉普拉斯算子检测边缘密度"""
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    roughness = np.var(laplacian)
    return min(roughness / 500.0, 1.0)

def _calculate_weave_score(self, gray: np.ndarray) -> float:
    """编织纹理：使用傅里叶变换检测周期性纹理"""
    f_transform = np.fft.fft2(gray)
    f_shift = np.fft.fftshift(f_transform)
    magnitude = np.abs(f_shift)
    # 提取中频区域能量（编织纹理特征）
    # ...

def _calculate_smoothness_score(self, gray: np.ndarray) -> float:
    """光滑度：基于高斯模糊后的差异"""
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    diff = np.abs(gray.astype(float) - blurred.astype(float))
    return 1.0 - (np.mean(diff) / 255.0)
```

##### 7. LLM 建议生成 (`generate_recommendations`)

调用豆包/ OpenAI API 生成个性化建议：

```python
async def generate_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
    # 构建 Prompt
    prompt = self._build_prompt(analysis)
    
    # 调用豆包 Responses API
    response = client.responses.create(
        model=model,  # doubao-seed-2-0-lite-260215
        input=[{
            "role": "user",
            "content": [
                {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                {"type": "input_text", "text": prompt}
            ]
        }]
    )
    
    # 解析 Markdown 响应
    # 识别 ### 洗涤步骤、### 所需工具、### 注意事项、### 保养建议 等章节
```

**Prompt 构建示例**：

```python
def _build_prompt(self, analysis: ShoeAnalysisResult) -> str:
    return f"""你是一位专业的鞋子清洗保养专家。请根据以下鞋子信息，生成详细的洗涤保养方案。

【鞋子信息】
- 品牌: {analysis.brand.brand} (置信度: {analysis.brand.confidence:.1%})
- 类别: {analysis.category.category} (置信度: {analysis.category.confidence:.1%})
- 材质: {analysis.material.material} (置信度: {analysis.material.confidence:.1%})
- 主要颜色: {analysis.colors.primary_color}
- 颜色分布: {colors_str}
- 脏污程度: {analysis.dirt.dirt_level} (评分: {analysis.dirt.dirt_score:.1%})
- 是否有明显污渍: {'是' if analysis.dirt.has_stains else '否'}
- 整体状况: {analysis.condition}

请严格按照以下格式输出：
### 洗涤步骤
### 所需工具
### 注意事项
### 保养建议
"""
```

#### 使用示例

```python
from app.services.shoe_analysis_service import get_shoe_analysis_service

# 获取服务实例（单例）
service = get_shoe_analysis_service()

# 分析图片
results = await service.analyze_image(
    image_path="/path/to/shoe.jpg",
    confidence_threshold=0.5
)

# 处理结果
for result in results:
    print(f"品牌: {result.brand.brand}")
    print(f"类别: {result.category.category}")
    print(f"材质: {result.material.material}")
    print(f"颜色: {result.colors.primary_color}")
    print(f"脏污程度: {result.dirt.dirt_level}")
    
    # 生成建议
    recommendations = await service.generate_recommendations(result)
    print(f"洗涤建议: {recommendations['washing']}")
    print(f"保养建议: {recommendations['care']}")
```

#### 性能优化

1. **异步并行处理**：品牌、类别、颜色、脏污、材质分析并行执行
2. **模型懒加载**：服务首次使用时加载模型
3. **图片压缩**：LLM 调用前压缩图片（最大 1024x1024，JPEG 质量 85%）
4. **单例模式**：避免重复加载模型
5. **超时控制**：API 调用设置 120 秒超时

## 数据库设计

主要数据表：

- **users**: 用户信息
- **detection_tasks**: 检测任务
- **shoe_instances**: 检测到的鞋子实例
- **images**: 图片资源
- **model_inferences**: 模型推理记录
- **llm_suggestions**: LLM 生成的建议
- **user_favorites**: 用户收藏
- **user_corrections**: 用户纠正记录
- **model_registry**: 模型注册表

详细设计请参考 [数据库设计文档.md](./数据库设计文档.md)

## 角色权限

| 角色 | 值 | 权限 |
|------|-----|------|
| user | 1 | 普通用户，只能访问自己的数据 |
| admin | 2 | 管理员，可查看所有数据，管理模型和任务 |
| superadmin | 3 | 超级管理员，拥有所有权限 |

## 开发指南

### 添加新接口

1. 在 `app/routers/` 下创建或修改路由文件
2. 在 `app/schemas/` 下定义请求/响应模型
3. 在 `app/routers/__init__.py` 中注册路由

### 添加新模型

1. 在 `app/models/` 下创建模型文件
2. 继承 SQLModel 定义表结构
3. 在 `app/database.py` 中导入模型
4. 运行数据库迁移

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_shoe_detection.py

# 生成测试报告
pytest --cov=app --cov-report=html
```

## 部署指南

### Docker 部署

```bash
# 构建镜像
docker build -t shoes-backend .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/models:/app/models \
  --env-file .env \
  --name shoes-backend \
  shoes-backend
```

### 生产环境注意事项

1. **修改 SECRET_KEY**: 使用随机生成的强密钥
2. **关闭 DEBUG 模式**: 设置 `DEBUG=false`
3. **配置 HTTPS**: 使用反向代理（Nginx/Caddy）
4. **数据库备份**: 定期备份 MySQL 数据
5. **日志管理**: 配置日志轮转和收集
6. **监控告警**: 集成 Prometheus/Grafana

## 常见问题

### 1. 模型加载失败

检查模型文件是否存在：
```bash
ls models/shoe-detection/best.pt
ls models/shoe-brand-detection/best.pt
ls models/shoe-type-detection/shoes-recognizer-v4.pkl
```

### 2. 数据库连接失败

检查 MySQL 服务状态和连接配置：
```bash
# 测试连接
mysql -u root -p -e "SHOW DATABASES;"
```

### 3. GPU 不可用

检查 CUDA 和 PyTorch 安装：
```python
import torch
print(torch.cuda.is_available())
print(torch.cuda.device_count())
```

## 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/xxx`)
3. 提交更改 (`git commit -am 'Add xxx'`)
4. 推送到分支 (`git push origin feature/xxx`)
5. 创建 Pull Request

## 许可证

MIT License

## 联系方式

- 项目主页: https://github.com/your-org/shoes-recognition
- 问题反馈: https://github.com/your-org/shoes-recognition/issues
- 邮箱: support@shoecare.com

---

**版本**: v1.0.0  
**更新日期**: 2025-04-18
