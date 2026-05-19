"""
管理后台 - 系统配置管理模块路由

本模块实现系统配置管理相关的接口（只读）：
1. 获取系统配置
2. 获取模型运行时配置
"""

import os
import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


_system_config = {
    "siteName": "智能鞋类识别系统",
    "systemDescription": "基于YOLO深度学习模型的智能鞋类识别系统",
    "enableRegistration": True,
    "enableDetection": True,
    "enableSuggestions": True,
    "maxUploadSize": 10,
    "allowGuestDetection": True
}


@router.get("", response_model=ResponseModel)
async def get_config(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    from app.models.model_registry import ModelRegistry
    from sqlalchemy import select

    result = await db.execute(
        select(ModelRegistry.name).where(
            ModelRegistry.model_type == "llm",
            ModelRegistry.is_default == True
        )
    )
    default_llm = result.scalar_one_or_none()

    config = {**_system_config, "defaultLLMModel": default_llm or settings.OPENAI_MODEL}

    return ResponseModel(
        code=200,
        message="获取成功",
        data=config
    )


@router.get("/model-runtime", response_model=ResponseModel)
async def get_model_runtime_config(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    models_base = BASE_DIR / "models"

    detection_path = models_base / "shoe-detection" / "best.pt"
    brand_path = models_base / "shoe-brand-detection" / "best.pt"
    category_path = models_base / "shoe-type-detection" / "shoes-recognizer-v4.pkl"

    runtime_config = {
        "yolo": {
            "model_path": str(detection_path),
            "model_file_exists": detection_path.exists(),
            "confidence_threshold": settings.AI_CONFIDENCE_THRESHOLD,
            "framework": "Ultralytics YOLOv11"
        },
        "brand": {
            "model_path": str(brand_path),
            "model_file_exists": brand_path.exists(),
            "supported_brands": ["Nike", "Adidas", "Anta", "361°", "Erke", "Kappa", "Li-Ning", "New Balance", "Puma", "Xtep"],
            "framework": "Ultralytics YOLOv11"
        },
        "classifier": {
            "model_path": str(category_path),
            "model_file_exists": category_path.exists(),
            "framework": "FastAI / ResNet34",
            "num_categories": 36,
            "accuracy": "89.6%"
        },
        "color": {
            "algorithm": "HSV + K-means",
            "color_space": "HSV",
            "framework": "OpenCV + scikit-learn"
        },
        "material": {
            "algorithm": "Multi-Feature Fusion",
            "features": "颜色 + 纹理 + 边缘",
            "framework": "OpenCV"
        },
        "llm": {
            "model": settings.OPENAI_MODEL,
            "base_url": settings.OPENAI_BASE_URL,
            "api_configured": bool(settings.OPENAI_API_KEY),
            "framework": "OpenAI Compatible API"
        }
    }

    return ResponseModel(
        code=200,
        message="获取成功",
        data=runtime_config
    )
