# 智能鞋类识别小程序

基于AI技术的智能鞋类识别与洗护建议微信小程序，完整复现Web端功能，提供一致的用户体验。

## 项目概述

本项目是基于Vue Web端参考文档开发的微信小程序，实现了智能鞋类识别系统的全部核心功能，包括：

- **智能识别**：拍照识别鞋类类型、品牌、材质、颜色
- **脏污评估**：AI检测脏污程度和区域
- **洗护建议**：根据识别结果提供专业的洗护方案
- **社区交流**：用户分享洗护经验和问答
- **附近店铺**：推荐附近的洗鞋店
- **AI助手**：智能问答和洗护咨询

## 技术栈

- **框架**：微信小程序原生框架
- **样式**：WXSS + CSS变量
- **状态管理**：本地存储 + 全局数据
- **网络请求**：wx.request 封装
- **图片处理**：wx.chooseMedia / wx.previewImage

## 项目结构

```
shoes-miniprogram/
├── api/                      # API接口封装
│   ├── user.js              # 用户模块API
│   ├── recognition.js       # 识别模块API
│   ├── advice.js            # 洗护建议API
│   ├── community.js         # 社区模块API
│   └── index.js             # API统一导出
├── components/               # 公共组件
│   └── navigation-bar/      # 自定义导航栏
├── pages/                    # 页面文件
│   ├── index/               # 首页
│   ├── upload/              # 上传识别
│   ├── result/              # 识别结果
│   ├── advice/              # 洗护建议
│   ├── community/           # 社区
│   ├── user/                # 用户中心
│   ├── ai-assistant/        # AI助手
│   ├── history/             # 识别历史
│   ├── favorites/           # 收藏列表
│   ├── nearby-shops/        # 附近店铺
│   ├── login/               # 登录
│   ├── register/            # 注册
│   ├── profile-edit/        # 编辑资料
│   ├── post-detail/         # 帖子详情
│   └── create-post/         # 发布帖子
├── package-admin/           # 后台管理分包
│   └── pages/
├── utils/                    # 工具函数
│   ├── request.js           # 请求封装
│   └── auth.js              # 认证工具
├── app.js                   # 应用入口
├── app.json                 # 应用配置
├── app.wxss                 # 全局样式
├── project.config.json      # 项目配置
└── sitemap.json             # 站点地图
```

## 核心功能模块

### 1. 首页模块 (pages/index)
- Hero区域展示品牌形象
- 核心功能快捷入口
- 使用步骤说明
- 最近识别记录
- 热门社区内容

### 2. 上传识别模块 (pages/upload)
- 图片选择（相册/相机）
- 批量上传（最多3张）
- 图片预览和编辑
- 识别进度动画
- 拍摄建议提示

### 3. 识别结果模块 (pages/result)
- 原图展示与检测框
- 识别结果卡片
- 脏污程度评估
- 洗护建议入口
- 结果校正功能
- 相似推荐

### 4. 洗护建议模块 (pages/advice)
- 洗护方案展示
- 步骤向导（可交互）
- 禁忌提醒
- 附近店铺推荐
- 用户评价

### 5. 社区模块 (pages/community)
- 帖子列表
- 分类筛选
- 点赞评论
- 发布内容

### 6. 用户中心模块 (pages/user)
- 用户信息展示
- 统计数据
- 功能菜单
- 设置选项

## 视觉设计规范

### 色彩系统
```css
--primary-color: #1890ff;      /* 科技蓝 */
--primary-light: #40a9ff;      /* 浅蓝 */
--primary-dark: #096dd9;       /* 深蓝 */
--success-color: #52c41a;      /* 清新绿 */
--warning-color: #faad14;      /* 警告黄 */
--error-color: #f5222d;        /* 错误红 */
```

### 字体规范
- 标题：32-40rpx，font-weight: 600
- 正文：28-30rpx，font-weight: 400
- 辅助文字：22-26rpx，color: text-tertiary

### 间距规范
- 卡片内边距：32rpx
- 卡片间距：24rpx
- 页面边距：32rpx

### 圆角规范
- 小圆角：8rpx
- 中圆角：16rpx
- 大圆角：24rpx
- 按钮圆角：16rpx

## API接口说明

### 用户模块
- `POST /user/login` - 用户登录
- `POST /user/register` - 用户注册
- `GET /user/info` - 获取用户信息
- `PUT /user/info` - 更新用户信息

### 识别模块
- `POST /recognition/upload` - 上传图片识别
- `POST /recognition/batch-upload` - 批量上传
- `GET /recognition/result/{taskId}` - 获取识别结果
- `GET /recognition/progress/{taskId}` - 获取识别进度
- `POST /recognition/correction` - 提交校正
- `GET /recognition/history` - 获取历史记录

### 洗护建议模块
- `GET /advice/washing` - 获取洗涤建议
- `POST /advice/plan/{planId}/favorite` - 收藏方案
- `GET /advice/favorites` - 获取收藏列表
- `GET /advice/nearby-shops` - 获取附近店铺
- `POST /advice/rate` - 评价建议

### 社区模块
- `GET /community/posts` - 获取帖子列表
- `POST /community/posts` - 发布帖子
- `POST /community/posts/{postId}/like` - 点赞帖子
- `POST /community/comments` - 评论帖子

## 性能优化

### 1. 分包加载
- 后台管理模块使用分包
- 按需加载页面资源

### 2. 图片优化
- 使用 `lazy-load` 懒加载
- 压缩图片资源
- 使用 CDN 加速

### 3. 数据缓存
- 本地存储用户数据
- 缓存历史记录
- 缓存收藏列表

### 4. 请求优化
- 请求合并
- 防抖节流处理
- 错误重试机制

## 开发规范

### 命名规范
- 组件名：PascalCase
- 页面名：kebab-case
- 变量名：camelCase
- 常量名：UPPER_SNAKE_CASE

### 代码风格
- 使用 ES6+ 语法
- 异步使用 async/await
- 错误使用 try/catch

### 文件组织
- 相关文件放在一起
- 公共逻辑提取到 utils
- API 统一封装管理

## 部署指南

### 1. 开发环境准备
- 安装微信开发者工具
- 注册微信小程序账号
- 获取 AppID

### 2. 项目配置
- 修改 `project.config.json` 中的 appid
- 配置服务器域名（request、upload、download）
- 配置业务域名（webview）

### 3. 构建发布
- 上传代码到微信后台
- 提交审核
- 发布上线

### 4. 环境配置
```javascript
// utils/request.js
const BASE_URL = 'https://your-api-domain.com'; // 替换为实际API地址
```

## 注意事项

1. **图片资源**：请将示例图片替换为实际资源
2. **API地址**：修改 `utils/request.js` 中的 base URL
3. **权限申请**：根据功能需求申请相应权限
4. **隐私协议**：配置用户隐私保护指引

## 版本记录

### v1.0.0 (2026-02-16)
- 初始版本发布
- 完成核心功能开发
- 实现所有页面模块

## 联系方式

如有问题或建议，请联系开发团队。
