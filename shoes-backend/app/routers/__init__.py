"""
API 路由聚合模块

本模块负责将所有业务模块的路由聚合到一起，统一注册到 FastAPI 应用。

路由结构：
    /api/auth/*        - 认证模块（注册、登录、Token刷新）
    /api/users/*       - 用户模块（个人信息、收藏）
    /api/users/history/* - 检测历史模块（历史记录、公开状态切换）
    /api/users/community - 社区模块（公开检测列表）
    /api/detection/*   - 检测模块（图片上传、识别结果）
    /api/images/*      - 图片模块（图片获取、裁剪、删除）
    /api/admin/*       - 后台管理模块（仪表盘、用户管理）
    /api/advice/*      - 洗涤建议模块

使用示例：
    from app.routers import api_router

    app.include_router(api_router, prefix="/api")
"""

from fastapi import APIRouter

from app.routers import auth, user, history, community, detection, admin, image, advice


api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证模块"])

api_router.include_router(user.router, prefix="/users", tags=["用户模块"])

api_router.include_router(history.router, prefix="/users/history", tags=["检测历史模块"])

api_router.include_router(community.router, prefix="/users/community", tags=["社区模块"])

api_router.include_router(detection.router, prefix="/detection", tags=["检测模块"])

api_router.include_router(image.router, prefix="/images", tags=["图片模块"])

api_router.include_router(admin.router, prefix="/admin", tags=["后台管理模块"])

api_router.include_router(advice.router, prefix="/advice", tags=["洗涤建议模块"])
