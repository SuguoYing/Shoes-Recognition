# 智能鞋类识别系统 - API接口文档

## 基础信息

- **基础URL**: `/api`
- **请求格式**: JSON
- **认证方式**: Bearer Token

## 接口列表

### 一、用户模块

#### 1. 用户登录
- **接口**: `POST /user/login`
- **请求参数**:
```json
{
  "username": "string",
  "password": "string"
}
```
- **响应数据**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "userInfo": {
      "id": "1",
      "username": "user123",
      "nickname": "洗护达人",
      "avatar": "https://...",
      "role": "user"
    }
  }
}
```

#### 2. 用户注册
- **接口**: `POST /user/register`
- **请求参数**:
```json
{
  "username": "string",
  "password": "string",
  "email": "string",
  "phone": "string"
}
```

#### 3. 获取用户信息
- **接口**: `GET /user/info`
- **请求头**: `Authorization: Bearer {token}`

#### 4. 更新用户信息
- **接口**: `PUT /user/info`
- **请求参数**:
```json
{
  "nickname": "string",
  "avatar": "string",
  "email": "string",
  "phone": "string"
}
```

### 二、识别模块

#### 1. 上传图片识别
- **接口**: `POST /recognition/upload`
- **Content-Type**: `multipart/form-data`
- **请求参数**:
  - `file`: 图片文件 (JPG/PNG/WEBP, 最大10MB)
- **响应数据**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "taskId": "task_123456",
    "shoeType": "运动鞋",
    "shoeTypeConfidence": 95.5,
    "brand": "Nike",
    "brandConfidence": 88.2,
    "color": "白色",
    "material": "网布",
    "materialConfidence": 92.1,
    "dirtLevel": "light",
    "dirtAreas": [
      {
        "x": 0.2,
        "y": 0.3,
        "width": 0.1,
        "height": 0.1,
        "confidence": 85.5
      }
    ],
    "boundingBoxes": [
      {
        "x": 0.1,
        "y": 0.1,
        "width": 0.8,
        "height": 0.8,
        "label": "运动鞋",
        "confidence": 95.5
      }
    ],
    "processingTime": 1200,
    "status": "completed"
  }
}
```

#### 2. 批量上传
- **接口**: `POST /recognition/batch-upload`
- **Content-Type**: `multipart/form-data`
- **请求参数**:
  - `file0`, `file1`, `file2`: 图片文件 (最多3张)

#### 3. 获取识别结果
- **接口**: `GET /recognition/result/{taskId}`

#### 4. 获取识别进度
- **接口**: `GET /recognition/progress/{taskId}`
- **响应数据**:
```json
{
  "code": 200,
  "data": {
    "progress": 75,
    "status": "processing",
    "currentStep": "分析完成"
  }
}
```

#### 5. 提交校正
- **接口**: `POST /recognition/correction`
- **请求参数**:
```json
{
  "taskId": "string",
  "correctType": "string",
  "correctMaterial": "string",
  "feedback": "string"
}
```

#### 6. 获取历史记录
- **接口**: `GET /recognition/history`
- **查询参数**:
  - `page`: 页码 (默认1)
  - `size`: 每页数量 (默认10)

### 三、洗护建议模块

#### 1. 获取洗涤建议
- **接口**: `GET /advice/washing`
- **查询参数**:
  - `shoeType`: 鞋类类型
  - `material`: 材质
  - `dirtLevel`: 脏污程度 (light/medium/heavy)
- **响应数据**:
```json
{
  "code": 200,
  "data": {
    "id": "plan_123",
    "name": "网面运动鞋清洗方案",
    "category": "运动鞋",
    "material": "网布",
    "dirtLevel": "light",
    "steps": [
      {
        "order": 1,
        "title": "准备工作",
        "description": "准备软毛刷、中性洗涤剂、清水",
        "image": "https://..."
      }
    ],
    "warnings": ["禁止使用漂白剂", "避免阳光直射"],
    "estimatedTime": 30,
    "estimatedCost": 15,
    "waterTemperature": "30°C以下",
    "detergent": "中性洗涤剂",
    "tools": ["软毛刷", "干净毛巾", "鞋撑"]
  }
}
```

#### 2. 收藏洗涤方案
- **接口**: `POST /advice/plan/{planId}/favorite`

#### 3. 获取收藏列表
- **接口**: `GET /advice/favorites`

#### 4. 获取附近洗鞋店
- **接口**: `GET /advice/nearby-shops`
- **查询参数**:
  - `longitude`: 经度
  - `latitude`: 纬度
  - `radius`: 搜索半径 (km, 默认5)

#### 5. 评价洗涤建议
- **接口**: `POST /advice/rate`
- **请求参数**:
```json
{
  "planId": "string",
  "rating": 5,
  "comment": "string",
  "images": ["url1", "url2"]
}
```

### 四、社区模块

#### 1. 获取帖子列表
- **接口**: `GET /community/posts`
- **查询参数**:
  - `page`: 页码
  - `size`: 每页数量
  - `category`: 分类 (experience/question/showcase)
  - `sort`: 排序方式

#### 2. 发布帖子
- **接口**: `POST /community/posts`
- **请求参数**:
```json
{
  "title": "string",
  "content": "string",
  "category": "string",
  "images": ["url1", "url2"]
}
```

#### 3. 点赞帖子
- **接口**: `POST /community/posts/{postId}/like`

#### 4. 评论帖子
- **接口**: `POST /community/comments`
- **请求参数**:
```json
{
  "postId": "string",
  "content": "string",
  "parentId": "string"
}
```

### 五、后台管理模块

#### 1. 获取仪表盘统计数据
- **接口**: `GET /admin/dashboard/stats`

#### 2. 获取识别统计图表
- **接口**: `GET /admin/dashboard/recognition-chart`
- **查询参数**:
  - `days`: 天数 (默认7)

#### 3. 模型管理
- **获取模型列表**: `GET /admin/models`
- **切换模型**: `POST /admin/models/{modelId}/switch`
- **上传模型**: `POST /admin/models`

#### 4. 分类管理
- **获取分类**: `GET /admin/categories`
- **创建分类**: `POST /admin/categories`
- **更新分类**: `PUT /admin/categories/{categoryId}`
- **删除分类**: `DELETE /admin/categories/{categoryId}`

#### 5. 洗涤方案管理
- **获取方案列表**: `GET /admin/washing-plans`
- **创建方案**: `POST /admin/washing-plans`
- **更新方案**: `PUT /admin/washing-plans/{planId}`
- **删除方案**: `DELETE /admin/washing-plans/{planId}`

#### 6. 用户管理
- **获取用户列表**: `GET /admin/users`
- **更新用户状态**: `PUT /admin/users/{userId}/status`

#### 7. 内容审核
- **获取待审核内容**: `GET /admin/reviews/pending`
- **通过审核**: `POST /admin/reviews/{reviewId}/approve`
- **拒绝审核**: `POST /admin/reviews/{reviewId}/reject`

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权，需要登录 |
| 403 | 禁止访问，权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 状态码说明

### 识别状态
- `pending`: 等待处理
- `processing`: 处理中
- `completed`: 已完成
- `failed`: 处理失败

### 脏污程度
- `light`: 轻度脏污
- `medium`: 中度脏污
- `heavy`: 重度脏污
