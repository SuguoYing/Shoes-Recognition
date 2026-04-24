"""
管理后台 - 系统配置管理模块路由

本模块实现系统配置管理相关的接口（只读）：
1. 获取系统配置
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin


router = APIRouter()

logger = logging.getLogger(__name__)


# 系统配置（只读）
_system_config = {
    "siteName": "智能鞋类识别系统",
    "systemDescription": "基于YOLO深度学习模型的智能鞋类识别系统",
    "enableRegistration": True,
    "enableDetection": True,
    "enableSuggestions": True,
    "defaultLLMModel": "gpt-4o",
    "maxUploadSize": 10,
    "allowGuestDetection": True
}


@router.get("", response_model=ResponseModel)
async def get_config(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取系统配置
    
    返回当前系统配置信息（只读）。
    """
    return ResponseModel(
        code=200,
        message="获取成功",
        data=_system_config
    )
