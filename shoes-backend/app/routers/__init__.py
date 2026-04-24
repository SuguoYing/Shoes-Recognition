"""
API 路由聚合模块

本模块负责将所有业务模块的路由聚合到一起，统一注册到 FastAPI 应用。

路由结构：
    /api/auth/*        - 认证模块（注册、登录、Token刷新）
    /api/users/*       - 用户模块（个人信息、历史记录、收藏）
    /api/recognition/* - 识别模块（图片上传、识别结果、历史记录）
    /api/images/*      - 图片模块（图片获取、裁剪、删除）
    /api/admin/*       - 后台管理模块（仪表盘、用户管理）

使用示例：
    from app.routers import api_router

    app.include_router(api_router, prefix="/api")
"""

from fastapi import APIRouter

from app.routers import auth, user, detection, admin, image, advice


# 创建主路由器
api_router = APIRouter()

# 注册认证模块路由
# 前缀: /api/auth
# 标签: 认证模块
api_router.include_router(auth.router, prefix="/auth", tags=["认证模块"])

# 注册用户模块路由
# 前缀: /api/users
# 标签: 用户模块
api_router.include_router(user.router, prefix="/users", tags=["用户模块"])

# 注册识别模块路由
# 前缀: /api/recognition
# 标签: 识别模块
api_router.include_router(detection.router, prefix="/detection", tags=["检测模块"])

# 注册图片模块路由
# 前缀: /api/images
# 标签: 图片模块
api_router.include_router(image.router, prefix="/images", tags=["图片模块"])

# 注册后台管理模块路由
# 前缀: /api/admin
# 标签: 后台管理模块
api_router.include_router(admin.router, prefix="/admin", tags=["后台管理模块"])

# 注册洗涤建议模块路由
# 前缀: /api/advice
# 标签: 洗涤建议模块
api_router.include_router(advice.router, prefix="/advice", tags=["洗涤建议模块"])
