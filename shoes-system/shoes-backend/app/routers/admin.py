"""
后台管理路由聚合模块

本模块将所有后台管理相关的路由聚合到一起，统一注册到主路由器。

包含子模块：
    - admin_models: 模型管理
    - admin_statistics: 数据统计
    - admin_tasks: 任务管理
    - admin_user: 用户管理
    - admin_suggestions: 建议内容管理
    - admin_config: 系统配置
"""

from fastapi import APIRouter

from app.routers.models import router as models_router
from app.routers.statistics import router as statistics_router
from app.routers.tasks import router as tasks_router
from app.routers.user_manage import router as user_router
from app.routers.suggestions import router as suggestions_router
from app.routers.config import router as config_router

# 创建后台管理主路由器
router = APIRouter()

# 注册各子模块路由
router.include_router(models_router, prefix="/models")
router.include_router(statistics_router, prefix="/statistics")
router.include_router(tasks_router, prefix="/tasks")
router.include_router(user_router, prefix="/users")
router.include_router(suggestions_router, prefix="/suggestions")
router.include_router(config_router, prefix="/config")
