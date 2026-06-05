# 智能鞋类识别系统 - 前端应用

基于 Vue 3 + Element Plus 的智能鞋类识别与洗护建议平台前端应用。

## 功能特性

### 用户功能

- **智能识别**：上传鞋子照片，AI 自动识别类型、品牌、材质、颜色、脏污程度
- **实时进度**：检测任务多阶段处理状态实时展示（上传→检测→分类→分析→建议）
- **补充信息**：支持用户手动补充材质、脏污程度等辅助信息提高识别准确度
- **结果校正**：用户可对 AI 识别结果进行纠正，帮助模型持续优化
- **洗涤建议**：基于识别结果提供专业的 Markdown 格式洗涤方案和保养建议
- **历史记录**：完整的检测历史记录，支持分页浏览
- **收藏管理**：收藏感兴趣的识别结果，添加备注
- **个人中心**：个人资料管理、头像上传

### 管理后台功能

- **数据看板**：今日检测数、总用户数、成功率、平均处理时间等核心指标
- **趋势图表**：ECharts 可视化展示检测趋势（今日/本周/本月）
- **模型管理**：AI 模型列表查看、上传新模型、切换默认模型、删除模型
- **任务管理**：所有识别任务列表、任务详情查看、重试失败任务、取消/删除任务
- **建议内容管理**：LLM 生成的建议内容 CRUD 管理、搜索筛选
- **用户管理**：用户列表、详情查看、禁用/启用、角色修改、删除用户
- **系统设置**：系统配置查看

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue.js | 3.5.x | 渐进式 JavaScript 框架 |
| Vite | 8.x | 下一代前端构建工具 |
| Element Plus | 2.13.x | 基于 Vue 3 的 UI 组件库 |
| Pinia | 3.x | Vue 官方状态管理库 |
| Vue Router | 5.x | Vue.js 官方路由 |
| Axios | 1.15.x | HTTP 客户端 |
| ECharts | 6.x | 数据可视化图表库 |
| Marked | 18.x | Markdown 解析器 |
| Day.js | 1.11.x | 轻量级日期处理库 |

## 项目架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        浏览器                                │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Views    │  │Components│  │  Stores   │  │ Router   │   │
│  │ (页面)    │  │ (组件)   │  │ (状态)    │  │ (路由)   │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │              │              │         │
│       └─────────────┴──────────────┴──────────────┘         │
│                            │                                 │
│                    ┌───────▼────────┐                       │
│                    │     API 层      │                       │
│                    │  (src/api/)    │                       │
│                    └───────┬────────┘                       │
│                            │                                 │
│                    ┌───────▼────────┐                       │
│                    │   request.js   │                       │
│                    │  (Axios 封装)  │                       │
│                    └───────┬────────┘                       │
└────────────────────────────────────┼────────────────────────┘
                                     │
                              ┌──────▼──────┐
                              │   后端 API    │
                              │ :8000        │
                              └──────────────┘
```

### 目录结构

```
shoe-recognition/
├── public/                      # 静态资源目录
│   └── favicon.ico               # 网站图标
│
├── src/
│   ├── api/                      # API 接口层
│   │   ├── index.js              # 接口统一导出
│   │   ├── user.js               # 用户相关接口 (认证、资料、历史、收藏)
│   │   ├── recognition.js        # 识别任务接口 (提交、查询、反馈、校正)
│   │   ├── advice.js             # 洗涤建议接口
│   │   └── admin.js              # 后台管理接口 (统计、模型、任务、用户)
│   │
│   ├── components/               # 公共组件
│   │   └── common/
│   │       ├── Header.vue        # 顶部导航栏 (Logo、导航菜单、登录状态)
│   │       ├── Footer.vue        # 底部页脚 (版权信息、链接)
│   │       └── AIAssistant.vue   # AI 助手悬浮按钮
│   │
│   ├── router/                   # 路由配置
│   │   └── index.js              # 路由定义 + 导航守卫
│   │
│   ├── stores/                   # Pinia 状态管理
│   │   ├── index.js              # Store 统一导出
│   │   ├── user.js               # 用户状态 (认证信息、Token、历史记录)
│   │   └── recognition.js        # 识别状态 (当前任务、进度、结果)
│   │
│   ├── styles/                   # 全局样式
│   │   ├── main.css              # 全局基础样式
│   │   └── variables.css         # CSS 变量定义 (主题色、字体、间距)
│   │
│   ├── utils/                    # 工具函数
│   │   └── request.js            # Axios 实例封装 (拦截器、错误处理、Token刷新)
│   │
│   ├── views/                    # 页面视图
│   │   ├── Layout.vue            # 主布局容器 (Header + Footer + router-view)
│   │   ├── Home.vue              # 首页 (功能介绍、入口引导、使用流程)
│   │   ├── Upload.vue            # 图像识别页 (拖拽上传、补充信息、进度显示)
│   │   ├── Result.vue            # 识别结果页 (属性展示、结果校正、跳转建议)
│   │   ├── Advice.vue            # 洗涤建议页 (Markdown渲染、方案信息)
│   │   ├── User.vue              # 个人中心 (资料编辑、历史记录、收藏管理)
│   │   ├── Login.vue             # 登录页面
│   │   ├── Register.vue          # 注册页面
│   │   │
│   │   └── admin/                # 后台管理模块
│   │       ├── Layout.vue        # 管理后台布局 (侧边栏 + 顶栏 + 内容区)
│   │       ├── Dashboard.vue     # 数据看板 (统计卡片、趋势图表、模型状态)
│   │       ├── Models.vue        # 模型管理 (列表、上传、操作)
│   │       ├── Tasks.vue         # 任务管理 (表格、搜索、操作)
│   │       ├── Suggestions.vue   # 建议内容管理 (CRUD、Markdown预览)
│   │       ├── Users.vue         # 用户管理 (列表、详情、状态修改)
│   │       └── Settings.vue      # 系统设置 (配置查看)
│   │
│   ├── App.vue                   # 根组件
│   └── main.js                   # 应用入口 (注册插件、挂载应用)
│
├── index.html                    # HTML 入口模板
├── package.json                  # 项目依赖配置
├── vite.config.js                # Vite 构建配置 (代理、别名)
├── jsconfig.json                 # JavaScript 配置 (@ 别名)
└── .prettierrc.json              # Prettier 代码格式化配置
```

## 快速开始

### 环境要求

| 环境 | 版本要求 |
|------|----------|
| Node.js | ^20.19.0 或 >=22.12.0 |
| npm | >=10 |
| Python | 3.11+ (后端服务) |
| MySQL | 8.0+ (数据库) |

### 安装步骤

```bash
# 1. 克隆项目
git clone https://github.com/your-org/shoes-recognition.git
cd shoe-recognition

# 2. 安装依赖
npm install

# 3. 启动后端服务 (另开终端)
cd ../shoes-backend
python start.py

# 4. 启动前端开发服务器
npm run dev
```

访问 http://localhost:3000 即可使用。

### 可用脚本

```bash
# 开发模式运行 (热更新)
npm run dev

# 生产环境构建
npm run build

# 预览生产构建
npm run preview

# 代码格式化 (Prettier)
npm run format
```

## 开发配置

### Vite 配置 (`vite.config.js`)

```javascript
export default defineConfig({
  plugins: [vue()],
  
  // 路径别名
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  
  server: {
    port: 3000,                          // 开发服务器端口
    
    // API 代理配置 (解决跨域)
    proxy: {
      '/api': {
        target: 'http://localhost:8000',  // 后端地址
        changeOrigin: true,
        rewrite: (path) => path           // 保持原路径
      }
    }
  }
})
```

### CSS 变量 (`variables.css`)

项目使用 CSS 变量统一管理主题：

```css
:root {
  /* 主色调 */
  --primary-color: #4A90E2;
  --primary-light: #7FACF0;
  --primary-dark: #2E6DB4;
  
  /* 功能色 */
  --success-color: #52C41A;
  --warning-color: #FAAD14;
  --danger-color: #F5222D;
  --info-color: #1890FF;
  
  /* 文字颜色 */
  --text-primary: #262626;
  --text-regular: #595959;
  --text-secondary: #8C8C8C;
  
  /* 边框与背景 */
  --border-color: #E8E8E8;
  --background-color: #F5F7FA;
  
  /* 圆角 */
  --radius-small: 4px;
  --radius-base: 8px;
  --radius-large: 12px;
  
  /* 阴影 */
  --shadow-light: 0 2px 8px rgba(74, 144, 226, 0.08);
  --shadow-base: 0 4px 12px rgba(74, 144, 226, 0.12);
}
```

## 页面路由详解

### 前台路由

| 路由路径 | 组件文件 | 页面名称 | 权限 | 功能描述 |
|----------|----------|----------|------|----------|
| `/` | `Home.vue` | 首页 | 公开 | 产品介绍、功能特性、使用流程引导 |
| `/upload` | `Upload.vue` | 图像识别 | 公开 | 图片上传/拖拽、补充信息填写、任务提交 |
| `/result/:taskId` | `Result.vue` | 识别结果 | 公开 | AI 识别结果展示、属性详情、结果校正 |
| `/advice/:planId` | `Advice.vue` | 洗涤建议 | 公开 | Markdown 格式洗涤方案渲染、方案元信息 |
| `/user` | `User.vue` | 个人中心 | 需登录 | 个人资料、检测历史、收藏列表 |
| `/login` | `Login.vue` | 登录 | 公开 | 用户名密码登录 |
| `/register` | `Register.vue` | 注册 | 公开 | 新用户注册 |

### 后台管理路由

| 路由路径 | 组件文件 | 页面名称 | 权限 | 功能描述 |
|----------|----------|----------|------|----------|
| `/admin/dashboard` | `Dashboard.vue` | 数据看板 | 管理员 | 统计指标卡片、ECharts 趋势图、模型状态表 |
| `/admin/models` | `Models.vue` | 模型管理 | 管理员 | 模型列表、上传新模型、设置默认、删除 |
| `/admin/tasks` | `Tasks.vue` | 任务管理 | 管理员 | 任务列表、搜索筛选、重试/取消/删除 |
| `/admin/suggestions` | `Suggestions.vue` | 建议内容 | 管理员 | LLM 建议 CRUD、Markdown 编辑预览 |
| `/admin/users` | `Users.vue` | 用户管理 | 管理员 | 用户列表、详情、禁用/启用、角色管理 |
| `/admin/settings` | `Settings.vue` | 系统设置 | 管理员 | 系统配置信息查看 |

## API 接口层

### 接口封装结构

```
src/api/
├── index.js          # 统一导出所有 API 模块
├── user.js           # authApi + userApi
├── recognition.js    # detectionApi + historyApi + recognitionApi
├── advice.js         # adviceApi
└── admin.js          # adminApi
```

### 用户接口 (`user.js`)

```javascript
// 认证相关
authApi.register(data)          // POST /auth/register - 注册
authApi.login(data)             // POST /auth/login - 登录
authApi.logout()                // POST /auth/logout - 登出
authApi.refreshToken()          // POST /auth/refresh - 刷新 Token
authApi.getCurrentUser()        // GET /auth/me - 获取当前用户
authApi.updatePassword(data)    // PUT /auth/password - 修改密码
authApi.resetPassword(data)     // POST /auth/password/reset - 重置密码

// 用户资料
userApi.getProfile()            // GET /users/profile - 获取资料
userApi.updateProfile(data)     // PUT /users/profile - 更新资料
userApi.uploadAvatar(data)      // POST /users/avatar - 上传头像

// 历史与收藏
userApi.getHistory(params)      // GET /users/history - 检测历史
userApi.addFavorite(data)       // POST /users/favorites - 添加收藏
userApi.getFavorites(params)    // GET /users/favorites - 收藏列表
userApi.deleteFavorite(id)      // DELETE /users/favorites/{id} - 取消收藏
userApi.updateFavorite(id,data) // PUT /users/favorites/{id} - 更新备注
```

### 识别接口 (`recognition.js`)

```javascript
// 任务管理
detectionApi.submitTask(data)          // POST /detection/tasks - 提交检测任务
detectionApi.getTaskStatus(taskId)     // GET /detection/tasks/{id}/status - 查询状态
detectionApi.getTaskResults(taskId)    // GET /detection/tasks/{id}/results - 获取结果
detectionApi.cancelTask(taskId)        // DELETE /detection/tasks/{id} - 取消任务
detectionApi.submitFeedback(taskId,data)// POST /detection/tasks/{id}/feedback - 反馈
detectionApi.submitCorrection(id,data) // POST /detection/instances/{id}/corrections - 校正
detectionApi.getModelDetails(id)       // GET /detection/instances/{id}/model-details - 详情
```

### 管理接口 (`admin.js`)

```javascript
// 统计
adminApi.getStatistics()           // GET /admin/statistics
adminApi.getTrends(params)         // GET /admin/statistics/trends

// 模型管理
adminApi.getModels()               // GET /admin/models
adminApi.uploadModel(data)         // POST /admin/models
adminApi.setDefaultModel(id)       // PUT /admin/models/{id}/default
adminApi.deleteModel(id)           // DELETE /admin/models/{id}
adminApi.getModelAccuracy(type,params) // GET /admin/models/{type}/accuracy

// 任务管理
adminApi.getTasks(params)          // GET /admin/tasks
adminApi.getTaskDetail(taskId)     // GET /admin/tasks/{taskId}
adminApi.getLLMInput(taskId)       // GET /admin/tasks/{taskId}/llm-input
adminApi.retryTask(taskId)         // POST /admin/tasks/{taskId}/retry
adminApi.cancelTask(taskId)        // POST /admin/tasks/{taskId}/cancel
adminApi.deleteTask(taskId)        // DELETE /admin/tasks/{taskId}

// 建议管理
adminApi.getSuggestions(params)    // GET /admin/suggestions
adminApi.getSuggestionDetail(id)   // GET /admin/suggestions/{id}
adminApi.updateSuggestion(id,data) // PUT /admin/suggestions/{id}
adminApi.deleteSuggestion(id)      // DELETE /admin/suggestions/{id}
adminApi.getLLMModels()            // GET /admin/suggestions/models/list

// 用户管理
adminApi.getUsers(params)          // GET /admin/users
adminApi.getUserDetail(userId)     // GET /admin/users/{userId}
adminApi.updateUserStatus(userId,data) // PATCH /admin/users/{userId}/status
adminApi.updateUserRole(userId,data)   // PATCH /admin/users/{userId}/role
adminApi.deleteUser(userId)        // DELETE /admin/users/{userId}
```

## 状态管理

### User Store (`stores/user.js`)

```javascript
{
  state: {
    accessToken: '',           // JWT 访问令牌
    refreshToken: '',          // JWT 刷新令牌
    userInfo: {},              // 用户信息对象 {username, email, role, avatar_url...}
    historyList: [],           // 检测历史列表
    historyTotal: 0,           // 历史总数
    favoritesList: [],         // 收藏列表
    favoritesTotal: 0          // 收藏总数
  },
  
  getters: {
    isLoggedIn: Boolean,       // 是否已登录
    isAdmin: Boolean,          // 是否是管理员 (role === 'admin' || 'superadmin')
    userStats: Object          // 用户统计信息
  },
  
  actions: {
    register(data),            // 注册
    login(data),               // 登录 (存储 Token 和用户信息到 localStorage)
    logout(),                  // 登出 (清除所有本地数据)
    refreshAccessToken(),      // 刷新 Token
    getCurrentUser(),          // 获取最新用户信息
    initUserInfo(),            // 初始化用户信息 (补全 role 字段)
    getProfile(),              // 获取完整资料
    updateProfile(data),       // 更新资料
    uploadAvatar(file),        // 上传头像
    getHistory(params),        // 获取检测历史
    addFavorite(data),         // 添加收藏
    removeFavorite(id),        // 取消收藏
    getFavorites(params),      // 获取收藏列表
    updateFavoriteNote(id,data)// 更新收藏备注
  }
}
```

### Recognition Store (`stores/recognition.js`)

```javascript
{
  state: {
    currentTask: null,         // 当前任务对象
    taskStatus: null,          // 任务状态 {status, progress, stage, stage_message}
    taskResults: null,         // 任务结果 (包含 shoes 数组)
    recognitionHistory: [],    // 识别历史
    uploadProgress: 0,         // 上传进度 0-100
    currentStage: '',          // 当前阶段 (upload/detection/classification/analysis/advice)
    stageMessage: ''           // 阶段提示文字
  },
  
  getters: {
    isProcessing: Boolean,     // 是否正在处理中
    isCompleted: Boolean,      // 是否已完成
    isFailed: Boolean          // 是否失败
  },
  
  actions: {
    submitTask(data),          // 提交检测任务 (FormData)
    uploadImage(file,supplements), // 上传图片
    getTaskStatus(taskId),     // 获取任务状态
    getTaskResults(taskId),    // 获取任务结果
    getResult(taskId),         // 获取简化结果
    cancelTask(taskId),        // 取消任务
    submitFeedback(taskId,data), // 提交反馈
    submitCorrection(id,data), // 提交校正
    getHistory(params),        // 获取历史
    pollTaskStatus(taskId,callback,interval,maxAttempts) // 轮询任务状态
  }
}
```

## HTTP 请求封装

### Axios 配置 (`utils/request.js`)

```javascript
const request = axios.create({
  baseURL: '/api',           // 基础路径 (通过 Vite 代理转发)
  timeout: 30000,            // 30秒超时
  headers: {
    'Content-Type': 'application/json'
  }
})
```

### 请求拦截器

自动在请求头添加 Authorization Token：
```javascript
config.headers.Authorization = `Bearer ${accessToken}`
```

### 响应拦截器

**成功响应处理**：
- `code === 200`: 返回 data
- 其他 code: 显示错误消息并 reject

**错误处理**：
- **401 未授权**: 自动尝试刷新 Token，刷新失败则跳转登录页
- **403 禁止**: 清除用户信息，跳转登录页
- **其他错误**: 显示网络错误提示

### Token 刷新流程

```
请求返回 401 → 有 refreshToken? 
  ├─ 是 → 调用 refresh 接口 → 成功? 
  │         ├─ 是 → 重试原请求
  │         └─ 否 → 跳转登录页
  └─ 否 → 跳转登录页
```

## 路由守卫

### 导航守卫逻辑

```javascript
router.beforeEach(async (to) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 智能鞋类识别系统` : '智能鞋类识别系统'
  
  // 初始化用户信息
  await userStore.initUserInfo()
  
  // 权限检查
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }  // 重定向到登录
  }
  
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    return '/'  // 无权限返回首页
  }
})
```

### 路由元信息

```javascript
meta: {
  title: '页面标题',
  requiresAuth: true,       // 需要登录
  requiresAdmin: true       // 需要管理员权限
}
```

## 核心页面功能详解

### 上传页面 (`Upload.vue`)

**功能流程**：

```
[选择图片] → [图片预览] → [填写补充信息] → [开始识别] → [进度展示] → [跳转结果]
```

**支持的补充信息**：
- **材质选择**: 真皮/帆布/网面/合成革/绒面/橡胶/织物 (可自定义输入)
- **脏污程度**: 干净/轻微/中度/重度/严重
- **脏污描述**: 文本框自由描述
- **备注**: 其他特殊说明
- **识别选项**: 是否识别品牌 (可选，减少处理时间)

**进度阶段**：
| 阶段 | 说明 |
|------|------|
| upload | 图片上传中 |
| detection | YOLO 目标检测 |
| classification | 类别分类 |
| analysis | 多维度分析 |
| advice | LLM 生成建议 |

### 结果页面 (`Result.vue`)

**展示内容**：
- 任务状态标签 (进行中/已完成/失败)
- 处理耗时
- 每只鞋子的详细信息卡片：
  - **AI 识别结果**: 鞋类类型、品牌、颜色、材质 (含置信度)
  - **用户补充信息**: 手动指定的材质、脏污程度等
  - **最终属性**: 结合 AI 和用户信息的最终判定值
  - **洗涤方案预览**: 难度等级、预计时间

**交互功能**：
- 查看完整洗涤方案 (跳转到 Advice 页面)
- 结果校正对话框 (选择字段、填写正确值、说明原因)

### 洗涤建议页面 (`Advice.vue`)

**功能特点**：
- 使用 `marked` 库将 Markdown 渲染为 HTML
- 显示方案元信息 (品牌、颜色、难度、预计时间/花费)
- 显示 LLM 模型信息和 Token 使用量

### 数据看板 (`Dashboard.vue`)

**统计指标**：
- 今日检测数
- 总用户数 (含今日新增)
- 检测成功率
- 平均处理时间

**图表功能**：
- ECharts 折线图展示检测趋势 (支持日/周/月切换)
- 系统性能面板 (总检测次数、活跃用户、LLM耗时、成功率)
- 模型状态表格 (快速查看各模型加载情况)

## 开发规范

### 组件开发规范

```vue
<template>
  <!-- 使用语义化的 class 名称 -->
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

// Props 定义
const props = defineProps({
  title: String,
  items: Array
})

// Emits 定义
const emit = defineEmits(['update', 'delete'])

// 响应式数据
const loading = ref(false)
const formData = ref({})

// 计算属性
const filteredItems = computed(() => { ... })

// 生命周期
onMounted(async () => { ... })

// 方法
const handleSubmit = async () => { ... }

// 暴露给父组件的方法
defineExpose({ refresh })
</script>

<style scoped>
/* 使用 scoped 避免样式污染 */
/* 优先使用 CSS 变量 */
.container {
  color: var(--text-primary);
  background: var(--background-color);
}
</style>
```

### API 调用模式

```javascript
// 在组件中使用
import { detectionApi } from '@/api/recognition'
import { ElMessage } from 'element-plus'

const handleDetect = async () => {
  try {
    loading.value = true
    const res = await detectionApi.submitTask(formData.value)
    
    // 处理成功响应
    taskId.value = res.data.task_id
    
    // 跳转到结果页
    router.push(`/result/${taskId.value}`)
  } catch (error) {
    console.error('检测失败:', error)
    // 错误已在 request.js 中统一处理
  } finally {
    loading.value = false
  }
}
```

### 文件命名规范

| 类型 | 命名规则 | 示例 |
|------|----------|------|
| 组件文件 | PascalCase | `UserCard.vue` |
| 视图文件 | PascalCase | `Dashboard.vue` |
| 工具函数 | camelCase | `formatDate.js` |
| API 模块 | camelCase | `recognition.js` |
| Store 模块 | camelCase | `user.js` |
| 样式文件 | kebab-case | `main.css` |

## 部署指南

### 生产构建

```bash
# 构建
npm run build

# 输出到 dist/ 目录
# 包含压缩后的 JS/CSS/HTML
```

### Nginx 部署配置

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    root /path/to/dist;
    index index.html;
    
    # Gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml;
    gzip_min_length 1000;
    
    # SPA 路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API 反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # 支持大文件上传
        client_max_body_size 20m;
        proxy_read_timeout 120s;
    }
    
    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### Docker 部署

**Dockerfile**:
```dockerfile
# 构建阶段
FROM node:20-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**docker-compose.yml**:
```yaml
version: '3.8'
services:
  frontend:
    build: ./shoe-recognition
    ports:
      - "80:80"
    depends_on:
      - backend
  
  backend:
    build: ./shoes-backend
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
      - ./uploads:/app/uploads
    environment:
      - DATABASE_URL=mysql+aiomysql://root:password@db:3306/shoe_recognition
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
  
  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: shoe_recognition
    volumes:
      - mysql_data:/var/lib/mysql
  
  redis:
    image: redis:6-alpine
    volumes:
      - redis_data:/data

volumes:
  mysql_data:
  redis_data:
```

## 浏览器兼容性

| 浏览器 | 最低版本 |
|--------|----------|
| Chrome | >= 90 |
| Firefox | >= 88 |
| Safari | >= 14 |
| Edge | >= 90 |

> 注意：不支持 IE 浏览器

## 性能优化建议

### 开发环境优化

1. **开启 Vite 缓存**: 默认已启用，避免重复编译
2. **按需导入 Element Plus**: 减少打包体积
3. **使用动态路由懒加载**: 已配置，每个页面单独 chunk

### 生产环境优化

1. **CDN 加速静态资源**
2. **启用 Gzip/Brotli 压缩**
3. **合理配置缓存策略**
4. **图片懒加载和 WebP 格式**

## 常见问题

### Q1: 前端无法连接后端 API？

检查以下几点：
1. 后端服务是否启动在 `http://localhost:8000`
2. Vite 代理配置是否正确 (`vite.config.js`)
3. 浏览器控制台是否有 CORS 错误

### Q2: 登录后刷新页面丢失登录状态？

确保以下代码正常工作：
1. `localStorage` 中存储了 `accessToken`
2. `router.beforeEach` 中调用了 `initUserInfo()` 补全用户信息
3. 后端 Token 有效期配置合理

### Q3: 上传大文件超时？

调整超时时间：
```javascript
// vite.config.js
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      timeout: 60000  // 增加超时时间
    }
  }
}

// nginx 配置
proxy_read_timeout 120s;  # 增加 Nginx 超时
client_max_body_size 20m;  # 允许上传大小
```

### Q4: 如何修改主题色？

编辑 `src/styles/variables.css` 中的 CSS 变量：
```css
:root {
  --primary-color: #你的主色调;
}
```

## 相关文档

| 文档 | 路径 | 说明 |
|------|------|------|
| 后端 API 文档 | `../shoes-backend/API接口设计文档.md` | 完整的 RESTful API 规范 |
| 数据库设计文档 | `./数据库设计文档.md` | ER 图和表结构说明 |
| 后端 README | `../shoes-backend/README.md` | 后端部署和开发指南 |
| 核心服务文档 | `../shoes-backend/README.md` (核心服务详解章节) | AI 分析引擎详细说明 |

## 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/xxx`)
3. 安装依赖 (`npm install`)
4. 进行开发 (`npm run dev`)
5. 确保代码格式化 (`npm run format`)
6. 提交更改 (`git commit -am 'Add xxx'`)
7. 推送到分支 (`git push origin feature/xxx`)
8. 创建 Pull Request

## 许可证

MIT License

## 联系方式

- 项目主页: https://github.com/your-org/shoes-recognition
- 问题反馈: https://github.com/your-org/shoes-recognition/issues
- 邮箱: support@shoecare.com

---

**版本**: v0.0.0  
**更新日期**: 2025-04-18
