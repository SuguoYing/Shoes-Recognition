# API接口设计文档

## 1. 概述

### 1.1 基础信息

- **Base URL**: `http://localhost:8000/api`
- **协议**: HTTP/HTTPS
- **数据格式**: JSON
- **认证方式**: JWT Bearer Token
- **字符编码**: UTF-8

### 1.2 通用规范

- **时间格式**: ISO 8601（如 `2025-04-16T10:00:00Z`）
- **分页参数**:
  - `page`: 页码，从1开始，默认1
  - `page_size`: 每页数量，默认20，最大100
- **排序参数**:
  - `sort_by`: 排序字段
  - `sort_order`: 排序方向，`asc`（升序）/ `desc`（降序）
- **通用响应格式**:

```json
{
  "code": 200,
  "message": "操作成功",
  "data": { ... }
}
```

### 1.3 路由结构

| 路由前缀 | 说明 |
|---------|------|
| `/api/auth/*` | 认证模块（注册、登录、Token刷新） |
| `/api/users/*` | 用户模块（个人信息、历史记录、收藏） |
| `/api/detection/*` | 检测模块（图片上传、识别结果） |
| `/api/images/*` | 图片模块（图片获取、裁剪、删除） |
| `/api/advice/*` | 洗涤建议模块（方案详情） |
| `/api/admin/*` | 后台管理模块（仪表盘、用户管理、模型管理） |

---

## 2. 认证模块

### 2.1 用户注册

**接口**: `POST /auth/register`

**请求体**:

```json
{
  "username": "string, 4-50字符，必填",
  "email": "string, 邮箱格式，必填",
  "password": "string, 最少8位，必须包含字母和数字，必填",
  "nickname": "string, 可选"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "注册成功",
  "data": {
    "user_id": "uuid",
    "username": "shoefan123",
    "email": "user@example.com",
    "created_at": "2025-04-16T10:00:00Z"
  }
}
```

**错误码**:

- `1001`: 用户名已存在
- `1002`: 邮箱已注册
- `1003`: 密码强度不足
- `1004`: 用户名格式不正确

---

### 2.2 用户登录

**接口**: `POST /auth/login`

**请求体**:

```json
{
  "account": "string, 用户名或邮箱",
  "password": "string"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 1800,
    "user": {
      "user_id": "uuid",
      "username": "shoefan123",
      "nickname": "鞋控小王",
      "avatar_url": "https://cdn.xxx.com/avatar.jpg",
      "role": "user"
    }
  }
}
```

**错误码**:

- `1010`: 用户名或密码错误
- `1011`: 账号已被禁用
- `1012`: 登录过于频繁，请稍后再试

---

### 2.3 用户登出

**接口**: `POST /auth/logout`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "登出成功"
}
```

---

### 2.4 刷新Token

**接口**: `POST /auth/refresh`

**请求头**: `Authorization: Bearer {refresh_token}`

**响应**:

```json
{
  "code": 200,
  "message": "刷新成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_in": 1800
  }
}
```

**错误码**:

- `1020`: Token已过期
- `1021`: Token无效

---

### 2.5 获取当前用户信息

**接口**: `GET /auth/me`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "user_id": "uuid",
    "username": "shoefan123",
    "email": "user@example.com",
    "nickname": "鞋控小王",
    "avatar_url": "https://cdn.xxx.com/avatar.jpg",
    "role": "user",
    "is_active": true,
    "created_at": "2025-04-16T10:00:00Z",
    "last_login_at": "2025-04-16T10:00:00Z"
  }
}
```

---

### 2.6 修改密码

**接口**: `PUT /auth/password`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "old_password": "string, 当前密码",
  "new_password": "string, 新密码，最少8位"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "密码修改成功"
}
```

**错误码**:

- `1030`: 原密码错误
- `1031`: 新密码不能与旧密码相同

---

### 2.7 重置密码（忘记密码）

**接口**: `POST /auth/password/reset`

**请求体**:

```json
{
  "email": "string, 注册邮箱"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "重置链接已发送至邮箱"
}
```

---

## 3. 检测任务模块（核心）

### 3.1 提交检测任务（一步式）

**接口**: `POST /detection/tasks`

**Content-Type**: `multipart/form-data`

**请求参数**:

| 字段名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| image | File | 是 | 图片文件，支持jpg/png/webp，最大10MB |
| manual_material | String | 否 | 用户指定的材质（如"真皮"） |
| manual_dirt_level | String | 否 | 脏污程度：clean/light/medium/heavy/severe |
| manual_dirt_desc | String | 否 | 脏污具体描述 |
| user_notes | String | 否 | 附加说明 |
| detect_brand | Boolean | 否 | 是否识别品牌，默认true |
| priority | Boolean | 否 | 是否优先处理，默认false |

**响应**:

```json
{
  "code": 200,
  "message": "任务创建成功",
  "data": {
    "task_id": "uuid",
    "status": "pending",
    "estimated_time_ms": 8000
  }
}
```

**字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| task_id | string | 任务ID，用于后续查询状态和结果 |
| status | string | 任务状态：pending |
| estimated_time_ms | int | 预计处理耗时（毫秒） |

**错误码**:

- `3001`: 图片超过10MB
- `3002`: 不支持的图片格式
- `3003`: 图片损坏无法读取
- `3004`: 图片内容不合法

---

### 3.2 查询任务状态

**接口**: `GET /detection/tasks/{task_id}/status`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "task_id": "uuid",
    "status": "processing",
    "progress": 65,
    "stage": "parallel_inference",
    "stage_message": "正在分析材质..."
  }
}
```

**字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| task_id | string | 任务ID |
| status | string | 任务状态：pending/processing/completed/failed/cancelled |
| progress | int | 总体进度百分比（0-100） |
| stage | string | 当前阶段：upload/yolo_detection/parallel_inference/llm_generation/completed |
| stage_message | string | 当前阶段描述文字，用于前端展示 |

**错误码**:

- `3010`: 任务不存在
- `3011`: 无权访问该任务

---

### 3.3 获取完整检测结果

**接口**: `GET /detection/tasks/{task_id}/results`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `include_raw`: Boolean，是否包含模型原始输出，默认false

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "task_info": {
      "task_id": "uuid",
      "status": "completed",
      "total_processing_ms": 8500,
      "original_image": {
        "image_id": "uuid",
        "url": "/api/images/{image_id}",
        "width": 1920,
        "height": 1080
      }
    },
    "shoes": [
      {
        "instance_id": "uuid",
        "sequence": 1,
        "is_primary": true,
        "bbox": {
          "normalized": {"x": 0.15, "y": 0.20, "width": 0.35, "height": 0.40},
          "pixels": {"x": 288, "y": 216, "width": 672, "height": 432}
        },
        "cropped_image_url": "/api/images/crop/{instance_id}",
        "ai_recognition": {
          "shoe_type": {
            "value": "运动鞋",
            "confidence": 0.95,
            "model": "efficientnet-b3-v2.1"
          },
          "brand": {
            "value": "Nike",
            "confidence": 0.88,
            "model": "brand-net-v1.5"
          }
        },
        "user_supplements": {
          "manual_material": "网面",
          "manual_dirt_level": "medium",
          "manual_dirt_desc": "鞋头有泥渍，鞋侧有划痕",
          "user_notes": "这是限量版，请特别小心"
        },
        "final_attributes": {
          "shoe_type": "运动鞋",
          "brand": "Nike",
          "material": "网面",
          "color": "白黑配色",
          "dirt_level": "medium"
        },
        "washing_plan": {
          "suggestion_id": "uuid",
          "difficulty_level": "medium",
          "estimated_time": 35,
          "estimated_cost": 45.00,
          "content_markdown": "## 洗涤方案\n..."
        },
        "llm_metadata": {
          "model": "doubao-seed-2-0-lite-260215",
          "input_tokens": 1250,
          "output_tokens": 680
        }
      }
    ]
  }
}
```

**错误码**:

- `3010`: 任务不存在
- `3011`: 无权访问该任务
- `3012`: 任务未完成，无法获取结果
- `3020`: 未检测到鞋子

---

### 3.4 获取模型推理详情

**接口**: `GET /detection/instances/{instance_id}/model-details`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "instance_id": "uuid",
    "yolo_detection": {
      "confidence": 0.96,
      "bbox": [288, 216, 960, 648],
      "model_version": "yolov11n-shoe-v2",
      "processing_ms": 450
    },
    "parallel_inferences": [
      {
        "model_type": "classifier",
        "model_version": "efficientnet-b3-v2.1",
        "result": "运动鞋",
        "confidence": 0.95,
        "top5": [
          {"label": "运动鞋", "confidence": 0.95},
          {"label": "休闲鞋", "confidence": 0.03}
        ],
        "processing_ms": 320
      }
    ]
  }
}
```

---

### 3.5 取消检测任务

**接口**: `DELETE /detection/tasks/{task_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "任务已取消"
}
```

**错误码**:

- `3030`: 任务已完成，无法取消
- `3031`: 任务已取消

---

### 3.6 提交识别反馈

**接口**: `POST /detection/tasks/{task_id}/feedback`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "rating": 4,
  "comment": "识别很准确，洗涤建议很实用",
  "issue_type": "none"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "反馈提交成功"
}
```

---

### 3.7 纠正识别结果

**接口**: `POST /detection/instances/{instance_id}/corrections`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "field": "brand",
  "original_value": "Nike",
  "corrected_value": "Adidas",
  "reason": "品牌标识实际是Adidas的三条纹"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "纠正已提交，感谢您的反馈",
  "data": {
    "correction_id": "uuid",
    "status": "recorded"
  }
}
```

---

## 4. 用户数据模块

### 4.1 获取用户资料

**接口**: `GET /users/profile`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "user_id": "uuid",
    "username": "shoefan123",
    "email": "user@example.com",
    "nickname": "鞋控小王",
    "avatar_url": "/api/images/avatar/{filename}",
    "phone": "138****8888",
    "stats": {
      "total_detections": 25,
      "total_favorites": 8,
      "corrections_submitted": 3
    },
    "created_at": "2025-04-16T10:00:00Z"
  }
}
```

---

### 4.2 更新用户资料

**接口**: `PUT /users/profile`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "nickname": "新的昵称",
  "avatar_url": "https://cdn.xxx.com/new-avatar.jpg"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "资料更新成功",
  "data": {
    "nickname": "新的昵称",
    "avatar_url": "https://cdn.xxx.com/new-avatar.jpg",
    "updated_at": "2025-04-16T10:00:00Z"
  }
}
```

---

### 4.3 上传头像

**接口**: `POST /users/avatar`

**请求头**: `Authorization: Bearer {access_token}`

**Content-Type**: `multipart/form-data`

**请求参数**:

- `avatar`: File，头像图片，支持jpg/png，最大2MB

**响应**:

```json
{
  "code": 200,
  "message": "头像上传成功",
  "data": {
    "avatar_url": "/api/images/avatar/{filename}"
  }
}
```

**错误码**:

- `4005`: 头像大小超过2MB限制
- `4006`: 不支持的图片格式

---

### 4.4 获取检测历史

**接口**: `GET /users/history`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `page`: 页码，默认1
- `page_size`: 每页数量，默认20
- `start_date`: 开始日期（ISO 8601）
- `end_date`: 结束日期（ISO 8601）
- `status`: 状态筛选（pending/processing/completed/failed/cancelled）

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "task_id": "uuid",
        "status": "completed",
        "thumbnail_url": "/api/images/{image_id}",
        "primary_shoe": {
          "shoe_type": "运动鞋",
          "brand": "Nike",
          "confidence": 0.95
        },
        "created_at": "2025-04-16T10:00:00Z"
      }
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

### 4.5 收藏管理

#### 4.5.1 添加收藏

**接口**: `POST /users/favorites`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "instance_id": "uuid",
  "favorite_type": "shoe",
  "remark": "我的第一双Nike"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "收藏成功",
  "data": {
    "favorite_id": "uuid",
    "created_at": "2025-04-16T10:00:00Z"
  }
}
```

**错误码**:

- `4002`: 鞋实例不存在
- `4003`: 已收藏该鞋实例

---

#### 4.5.2 获取收藏列表

**接口**: `GET /users/favorites`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `page`: 页码，默认1
- `page_size`: 每页数量，默认20

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "favorite_id": "uuid",
        "instance_id": "uuid",
        "remark": "我的第一双Nike",
        "shoe_info": {
          "shoe_type": "运动鞋",
          "brand": "Nike",
          "material": "网面",
          "thumbnail_url": "/api/images/crop/{instance_id}"
        },
        "created_at": "2025-04-16T10:00:00Z"
      }
    ],
    "total": 8,
    "page": 1,
    "page_size": 20
  }
}
```

---

#### 4.5.3 取消收藏

**接口**: `DELETE /users/favorites/{favorite_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "已取消收藏"
}
```

**错误码**:

- `4004`: 未找到收藏记录

---

#### 4.5.4 更新收藏备注

**接口**: `PUT /users/favorites/{favorite_id}`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "remark": "更新后的备注"
}
```

**响应**:

```json
{
  "code": 200,
  "message": "备注更新成功"
}
```

---

## 5. 图片资源模块

### 5.1 获取原图

**接口**: `GET /images/{image_id}`

**认证**: 可选（公开访问，但登录用户会进行权限检查）

**响应**: 图片文件（二进制）

**错误码**:

- `5001`: 图片不存在
- `5002`: 无权访问该图片

---

### 5.2 获取裁剪图

**接口**: `GET /images/crop/{instance_id}`

**认证**: 可选（公开访问，但登录用户会进行权限检查）

**查询参数**:

- `size`: 图片尺寸，可选值：`original`/`large`/`medium`/`small`，默认`medium`

**响应**: 图片文件（二进制）

**错误码**:

- `5003`: 鞋实例不存在
- `5004`: 原图不存在

---

### 5.3 删除图片

**接口**: `DELETE /images/{image_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "图片已删除"
}
```

---

### 5.4 获取头像

**接口**: `GET /images/avatar/{filename}`

**认证**: 无需认证（公开访问）

**响应**: 头像图片文件（二进制）

**错误码**:

- `5005`: 头像不存在

---

## 6. 洗涤建议模块

### 6.1 获取洗涤方案详情

**接口**: `GET /advice/plan/{plan_id}`

**认证**: 可选（公开访问，但登录用户会进行权限检查）

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "planId": "uuid",
    "name": "运动鞋",
    "category": "运动鞋",
    "material": "网面",
    "brand": "Nike",
    "color": "白黑配色",
    "dirtLevel": "medium",
    "difficultyLevel": "medium",
    "estimatedTime": 35,
    "estimatedCost": 45.00,
    "contentMarkdown": "## 洗涤方案\n...",
    "steps": [
      {
        "order": 1,
        "title": "预处理",
        "description": "...",
        "tips": ["..."]
      }
    ],
    "llmModel": "doubao-seed-2-0-lite-260215",
    "inputTokens": 1250,
    "outputTokens": 680,
    "createdAt": "2025-04-16T10:00:00Z"
  }
}
```

**错误码**:

- `6001`: 洗涤方案不存在
- `6002`: 无权访问该方案

---

## 7. 管理后台模块

### 7.1 模型管理

#### 7.1.1 获取模型列表

**接口**: `GET /admin/models`

**请求头**: `Authorization: Bearer {access_token}`（需要管理员权限）

**查询参数**:

- `model_type`: 模型类型筛选（yolo/classifier/brand/material/color/llm）
- `is_active`: 是否启用筛选

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": [
    {
      "model_id": "uuid",
      "model_type": "classifier",
      "name": "鞋型分类器",
      "version": "v2.1",
      "is_default": true,
      "is_active": true,
      "accuracy": 0.95,
      "total_inferences": 15000,
      "created_at": "2025-04-16T10:00:00Z"
    }
  ]
}
```

---

#### 7.1.2 上传新模型

**接口**: `POST /admin/models`

**请求头**: `Authorization: Bearer {access_token}`

**Content-Type**: `multipart/form-data`

**请求参数**:

- `model_file`: File，模型文件
- `model_type`: String，模型类型
- `name`: String，模型名称
- `version`: String，版本号
- `description`: String，描述
- `is_default`: Boolean，是否设为默认

**响应**:

```json
{
  "code": 200,
  "message": "模型上传成功",
  "data": {
    "model_id": "uuid",
    "model_type": "classifier",
    "name": "鞋型分类器",
    "version": "v2.1",
    "is_default": false
  }
}
```

**错误码**:

- `6002`: 该类型和版本的模型已存在
- `6004`: 无效的模型类型
- `6005`: 模型上传失败

---

#### 7.1.3 切换默认模型

**接口**: `PUT /admin/models/{model_id}/default`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "默认模型已切换"
}
```

**错误码**:

- `6001`: 模型不存在

---

#### 7.1.4 获取模型准确率统计

**接口**: `GET /admin/models/{model_type}/accuracy`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `start_date`: 开始日期
- `end_date`: 结束日期

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "model_type": "brand",
    "overall_accuracy": 0.88,
    "total_samples": 5000,
    "total_corrections": 600,
    "by_category": [
      {"category": "Nike", "accuracy": 0.92, "samples": 1200},
      {"category": "Adidas", "accuracy": 0.89, "samples": 800}
    ]
  }
}
```

---

#### 7.1.5 更新模型信息

**接口**: `PUT /admin/models/{model_id}`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "name": "新名称",
  "description": "新描述",
  "is_active": true,
  "accuracy": 0.96
}
```

**响应**:

```json
{
  "code": 200,
  "message": "模型更新成功"
}
```

---

#### 7.1.6 删除模型

**接口**: `DELETE /admin/models/{model_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "模型已删除"
}
```

---

### 7.2 数据统计

#### 7.2.1 系统概览

**接口**: `GET /admin/statistics`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "users": {
      "total": 1000,
      "active_today": 150,
      "new_today": 20
    },
    "detections": {
      "total": 5000,
      "today": 120,
      "success_rate": 0.95
    },
    "performance": {
      "avg_processing_ms": 8500,
      "avg_llm_ms": 2100
    }
  }
}
```

---

#### 7.2.2 检测趋势

**接口**: `GET /admin/statistics/trends`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `type`: 类型，day/week/month，默认day
- `start_date`: 开始日期
- `end_date`: 结束日期

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": [
    {
      "date": "2025-04-10",
      "detections": 45,
      "users": 12
    },
    {
      "date": "2025-04-11",
      "detections": 52,
      "users": 15
    }
  ]
}
```

---

### 7.3 任务管理

#### 7.3.1 获取所有任务列表

**接口**: `GET /admin/tasks`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `page`: 页码，默认1
- `page_size`: 每页数量，默认20
- `status`: 状态筛选
- `user_id`: 用户ID筛选
- `start_date`: 开始日期
- `end_date`: 结束日期

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "task_id": "uuid",
        "status": "completed",
        "progress": 100,
        "thumbnail_url": "/api/images/{image_id}",
        "primary_shoe": {
          "shoe_type": "运动鞋",
          "brand": "Nike",
          "confidence": 0.95
        },
        "processing_time_ms": 8500,
        "error_code": null,
        "error_message": null,
        "user": {
          "user_id": "uuid",
          "username": "shoefan123",
          "email": "user@example.com"
        },
        "created_at": "2025-04-16T10:00:00Z",
        "completed_at": "2025-04-16T10:00:10Z"
      }
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

#### 7.3.2 获取任务详情

**接口**: `GET /admin/tasks/{task_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "task_id": "uuid",
    "status": "completed",
    "user": {
      "user_id": "uuid",
      "username": "shoefan123",
      "email": "user@example.com"
    },
    "shoes": [
      {
        "instance_id": "uuid",
        "sequence": 1,
        "is_primary": true,
        "shoe_type": "运动鞋",
        "brand": "Nike",
        "material": "网面",
        "color": "白黑配色",
        "dirt_level": "medium",
        "confidence": 0.95,
        "correction_count": 0
      }
    ],
    "created_at": "2025-04-16T10:00:00Z",
    "completed_at": "2025-04-16T10:00:10Z"
  }
}
```

---

#### 7.3.3 查看LLM原始输入

**接口**: `GET /admin/tasks/{task_id}/llm-input`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "task_id": "uuid",
    "llm_input_context": {
      "shoe_type": "运动鞋",
      "brand": "Nike",
      "material": "网面",
      "color": "白黑配色",
      "dirt_level": "medium"
    },
    "raw_response": "...",
    "llm_model": "doubao-seed-2-0-lite-260215",
    "input_token_count": 1250,
    "output_token_count": 680,
    "content_markdown": "## 洗涤方案\n..."
  }
}
```

---

#### 7.3.4 重试失败任务

**接口**: `POST /admin/tasks/{task_id}/retry`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "任务已重新提交",
  "data": {
    "task_id": "uuid",
    "status": "pending"
  }
}
```

**错误码**:

- `8002`: 任务未失败，无法重试
- `8003`: 任务已完成，无法重试

---

#### 7.3.5 取消任务

**接口**: `POST /admin/tasks/{task_id}/cancel`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "任务已取消"
}
```

---

#### 7.3.6 删除任务

**接口**: `DELETE /admin/tasks/{task_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "任务已删除"
}
```

---

### 7.4 建议内容管理

#### 7.4.1 获取建议内容列表

**接口**: `GET /admin/suggestions`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `page`: 页码，默认1
- `page_size`: 每页数量，默认20
- `keyword`: 搜索关键词
- `difficulty`: 难度筛选 (easy/medium/hard)
- `llm_model`: 模型筛选

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "suggestion_id": "uuid",
        "instance_id": "uuid",
        "shoe_type": "运动鞋",
        "brand": "Nike",
        "material": "网面",
        "difficulty_level": "medium",
        "estimated_time": 35,
        "estimated_cost": 45.00,
        "content_preview": "## 洗涤方案...",
        "llm_model": "doubao-seed-2-0-lite-260215",
        "input_token_count": 1250,
        "output_token_count": 680,
        "created_at": "2025-04-16T10:00:00Z"
      }
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

#### 7.4.2 获取建议内容详情

**接口**: `GET /admin/suggestions/{suggestion_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "suggestion_id": "uuid",
    "instance_id": "uuid",
    "shoe_info": {
      "shoe_type": "运动鞋",
      "brand": "Nike",
      "material": "网面",
      "color": "白黑配色",
      "dirt_level": "medium"
    },
    "difficulty_level": "medium",
    "estimated_time": 35,
    "estimated_cost": 45.00,
    "content_markdown": "## 洗涤方案\n...",
    "llm_input_context": {...},
    "raw_llm_response": "...",
    "llm_model": "doubao-seed-2-0-lite-260215",
    "input_token_count": 1250,
    "output_token_count": 680,
    "created_at": "2025-04-16T10:00:00Z"
  }
}
```

**错误码**:

- `8001`: 建议内容不存在

---

#### 7.4.3 更新建议内容

**接口**: `PUT /admin/suggestions/{suggestion_id}`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "content_markdown": "## 洗涤方案\n...",
  "difficulty_level": "medium",
  "estimated_time": 35,
  "estimated_cost": 45.00
}
```

**响应**:

```json
{
  "code": 200,
  "message": "更新成功",
  "data": {
    "suggestion_id": "uuid"
  }
}
```

---

#### 7.4.4 删除建议内容

**接口**: `DELETE /admin/suggestions/{suggestion_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "删除成功"
}
```

---

#### 7.4.5 获取LLM模型列表

**接口**: `GET /admin/suggestions/models/list`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": [
    "doubao-seed-2-0-lite-260215",
    "gpt-4o"
  ]
}
```

---

### 7.5 用户管理

#### 7.5.1 获取用户列表

**接口**: `GET /admin/users`

**请求头**: `Authorization: Bearer {access_token}`

**查询参数**:

- `page`: 页码，默认1
- `page_size`: 每页数量，默认20
- `keyword`: 搜索关键词（用户名/邮箱）
- `role`: 角色筛选：1-用户/2-管理员/3-超级管理员
- `is_active`: 状态筛选

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "user_id": "uuid",
        "username": "shoefan123",
        "email": "user@example.com",
        "nickname": "鞋控小王",
        "role": "user",
        "role_value": 1,
        "is_active": true,
        "detection_count": 25,
        "last_login_at": "2025-04-16T10:00:00Z",
        "created_at": "2025-04-16T10:00:00Z"
      }
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

#### 7.5.2 获取用户详情

**接口**: `GET /admin/users/{user_id}`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "user_id": "uuid",
    "username": "shoefan123",
    "email": "user@example.com",
    "nickname": "鞋控小王",
    "avatar_url": "/api/images/avatar/{filename}",
    "role": "user",
    "is_active": true,
    "stats": {
      "total_detections": 25,
      "completed_detections": 23,
      "total_favorites": 8
    },
    "last_login_at": "2025-04-16T10:00:00Z",
    "created_at": "2025-04-16T10:00:00Z"
  }
}
```

---

#### 7.5.3 更新用户状态

**接口**: `PATCH /admin/users/{user_id}/status`

**请求头**: `Authorization: Bearer {access_token}`

**请求体**:

```json
{
  "is_active": false
}
```

**响应**:

```json
{
  "code": 200,
  "message": "用户状态已更新"
}
```

**错误码**:

- `9002`: 不能修改自己的状态
- `9004`: 无权修改同级或更高级管理员账户

---

#### 7.5.4 更新用户角色

**接口**: `PATCH /admin/users/{user_id}/role`

**请求头**: `Authorization: Bearer {access_token}`（需要超级管理员权限）

**请求体**:

```json
{
  "role": 2
}
```

**响应**:

```json
{
  "code": 200,
  "message": "用户角色已更新"
}
```

**错误码**:

- `9006`: 无效的角色值

---

#### 7.5.5 删除用户

**接口**: `DELETE /admin/users/{user_id}`

**请求头**: `Authorization: Bearer {access_token}`（需要超级管理员权限）

**响应**:

```json
{
  "code": 200,
  "message": "用户已删除"
}
```

**错误码**:

- `9003`: 不能删除自己
- `9005`: 不能删除超级管理员账户

---

### 7.6 系统配置

#### 7.6.1 获取系统配置

**接口**: `GET /admin/config`

**请求头**: `Authorization: Bearer {access_token}`

**响应**:

```json
{
  "code": 200,
  "message": "获取成功",
  "data": {
    "siteName": "智能鞋类识别系统",
    "systemDescription": "基于YOLO深度学习模型的智能鞋类识别系统",
    "enableRegistration": true,
    "enableDetection": true,
    "enableSuggestions": true,
    "defaultLLMModel": "gpt-4o",
    "maxUploadSize": 10,
    "allowGuestDetection": true
  }
}
```

---

## 8. 系统接口

### 8.1 健康检查

**接口**: `GET /health`

**认证**: 无需认证

**响应**:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-04-16T10:00:00Z"
}
```

---

## 附录 A：错误码汇总

### 认证模块 (1000-1099)

| 错误码 | 说明 |
|--------|------|
| 1001 | 用户名已存在 |
| 1002 | 邮箱已注册 |
| 1003 | 密码强度不足 |
| 1004 | 用户名格式不正确 |
| 1010 | 用户名或密码错误 |
| 1011 | 账号已被禁用 |
| 1012 | 登录过于频繁 |
| 1020 | Token已过期 |
| 1021 | Token无效 |
| 1022 | 未授权访问 |
| 1030 | 原密码错误 |
| 1031 | 新密码不能与旧密码相同 |

### 检测模块 (3000-3099)

| 错误码 | 说明 |
|--------|------|
| 3001 | 图片超过10MB |
| 3002 | 不支持的图片格式 |
| 3003 | 图片损坏无法读取 |
| 3004 | 图片内容不合法 |
| 3010 | 任务不存在 |
| 3011 | 无权访问该任务 |
| 3012 | 任务未完成，无法获取结果 |
| 3020 | 未检测到鞋子 |
| 3030 | 任务已完成，无法取消 |
| 3031 | 任务已取消 |
| 3050 | 鞋实例不存在 |

### 用户模块 (4000-4099)

| 错误码 | 说明 |
|--------|------|
| 4001 | 用户不存在 |
| 4002 | 鞋实例不存在 |
| 4003 | 已收藏该鞋实例 |
| 4004 | 未找到收藏记录 |
| 4005 | 头像大小超过2MB限制 |
| 4006 | 不支持的图片格式 |

### 图片模块 (5000-5099)

| 错误码 | 说明 |
|--------|------|
| 5001 | 图片不存在 |
| 5002 | 无权访问该图片 |
| 5003 | 鞋实例不存在 |
| 5004 | 原图不存在 |
| 5005 | 头像不存在 |

### 模型管理 (6000-6099)

| 错误码 | 说明 |
|--------|------|
| 6001 | 模型不存在 |
| 6002 | 该类型和版本的模型已存在 |
| 6003 | 需要管理员权限 |
| 6004 | 无效的模型类型 |
| 6005 | 模型上传失败 |

### 洗涤建议 (6000-6099)

| 错误码 | 说明 |
|--------|------|
| 6001 | 洗涤方案不存在 |
| 6002 | 无权访问该方案 |

### 任务管理 (8000-8099)

| 错误码 | 说明 |
|--------|------|
| 8000 | 无效的状态筛选 |
| 8001 | 任务不存在 |
| 8002 | 任务未失败，无法重试 |
| 8003 | 任务已完成 |
| 8004 | 建议内容不存在 |

### 用户管理 (9000-9099)

| 错误码 | 说明 |
|--------|------|
| 9001 | 用户不存在 |
| 9002 | 不能修改自己的状态 |
| 9003 | 不能删除自己 |
| 9004 | 无权修改管理员账户 |
| 9005 | 无权删除管理员账户 |
| 9006 | 无效的角色值 |

---

## 附录 B：角色权限说明

| 角色 | 值 | 权限说明 |
|------|-----|----------|
| user | 1 | 普通用户，只能访问自己的数据 |
| admin | 2 | 管理员，可以查看所有用户数据，管理模型和任务 |
| superadmin | 3 | 超级管理员，拥有所有权限，包括用户管理 |

---

## 附录 C：模型类型说明

| 类型 | 说明 |
|------|------|
| yolo | 目标检测模型，用于检测鞋子位置 |
| classifier | 分类模型，用于识别鞋型 |
| brand | 品牌识别模型 |
| material | 材质识别模型 |
| color | 颜色识别模型 |
| llm | 大语言模型，用于生成洗涤建议 |

---

## 附录 D：任务状态说明

| 状态 | 说明 |
|------|------|
| pending | 待处理，任务已创建但尚未开始 |
| processing | 处理中，正在进行AI分析 |
| completed | 已完成，结果已生成 |
| failed | 失败，处理过程中出现错误 |
| cancelled | 已取消，用户主动取消或超时 |

---

## 附录 E：处理阶段说明

| 阶段 | 说明 | 进度 |
|------|------|------|
| upload | 图片上传完成 | 10% |
| yolo_detection | YOLO目标检测 | 30% |
| parallel_inference | 并行模型推理 | 60% |
| llm_generation | LLM生成建议 | 90% |
| completed | 处理完成 | 100% |

---

**文档信息**

- **版本**: v1.0
- **适用系统**: 鞋类识别与洗涤建议系统
- **最后更新**: 2025-04-18
- **作者**: 技术团队
