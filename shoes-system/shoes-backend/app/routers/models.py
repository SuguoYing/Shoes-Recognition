"""
管理后台 - 模型管理模块路由

本模块实现模型管理相关的所有接口：
1. 获取模型列表
2. 上传新模型
3. 切换默认模型
4. 获取模型准确率统计
"""

import os
import uuid
import logging
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, update

from app.database import get_db
from app.models.user import User
from app.models.model_registry import ModelRegistry, ModelRegistryCreate, ModelRegistryUpdate, ModelRegistryResponse
from app.models.model_inference import ModelInference
from app.models.user_correction import UserCorrection
from app.schemas.common import ResponseModel
from app.dependencies import get_current_user, get_current_admin
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


class ModelErrorCode:
    """模型相关错误码"""
    MODEL_NOT_FOUND = (6001, "模型不存在")
    MODEL_EXISTS = (6002, "该类型和版本的模型已存在")
    NO_PERMISSION = (6003, "需要管理员权限")
    INVALID_MODEL_TYPE = (6004, "无效的模型类型")
    MODEL_UPLOAD_FAILED = (6005, "模型上传失败")


VALID_MODEL_TYPES = ["yolo", "classifier", "brand", "material", "color", "llm"]


@router.get("", response_model=ResponseModel)
async def get_models(
    model_type: Optional[str] = Query(None, description="模型类型筛选"),
    is_active: Optional[bool] = Query(None, description="是否启用筛选"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取模型列表
    
    返回系统中所有注册的模型信息，支持按类型和状态筛选。
    """
    conditions = []
    
    if model_type:
        if model_type not in VALID_MODEL_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": 6004, "message": "无效的模型类型"}
            )
        conditions.append(ModelRegistry.model_type == model_type)
    
    if is_active is not None:
        conditions.append(ModelRegistry.is_active == is_active)
    
    query = select(ModelRegistry)
    if conditions:
        query = query.where(*conditions)
    query = query.order_by(desc(ModelRegistry.is_default), desc(ModelRegistry.created_at))
    
    result = await db.execute(query)
    models = result.scalars().all()
    
    items = []
    for model in models:
        items.append({
            "model_id": model.model_id,
            "model_type": model.model_type,
            "name": model.name,
            "version": model.version,
            "is_default": model.is_default,
            "is_active": model.is_active,
            "accuracy": float(model.accuracy) if model.accuracy else None,
            "total_inferences": model.total_inferences,
            "created_at": model.created_at.isoformat() if model.created_at else None
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=items
    )


@router.post("", response_model=ResponseModel)
async def upload_model(
    model_file: UploadFile = File(..., description="模型文件"),
    model_type: str = Form(..., description="模型类型"),
    name: str = Form(..., description="模型名称"),
    version: str = Form(..., description="版本号"),
    description: Optional[str] = Form(None, description="模型描述"),
    is_default: bool = Form(False, description="是否设为默认"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    上传新模型
    
    上传模型文件并注册到系统中。
    """
    if model_type not in VALID_MODEL_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 6004, "message": "无效的模型类型"}
        )
    
    existing = await db.execute(
        select(ModelRegistry).where(
            ModelRegistry.model_type == model_type,
            ModelRegistry.version == version
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 6002, "message": "该类型和版本的模型已存在"}
        )
    
    model_dir = os.path.join(settings.UPLOAD_DIR, "models", model_type)
    os.makedirs(model_dir, exist_ok=True)
    
    file_extension = model_file.filename.split(".")[-1] if "." in model_file.filename else "pt"
    stored_filename = f"{model_type}_{version}_{uuid.uuid4().hex[:8]}.{file_extension}"
    file_path = os.path.join(model_dir, stored_filename)
    
    try:
        content = await model_file.read()
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        logger.error(f"模型上传失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 6005, "message": "模型上传失败"}
        )
    
    if is_default:
        await db.execute(
            update(ModelRegistry)
            .where(ModelRegistry.model_type == model_type)
            .values(is_default=False)
        )
    
    model_record = ModelRegistry(
        model_id=str(uuid.uuid4()),
        model_type=model_type,
        name=name,
        version=version,
        file_path=file_path,
        description=description,
        is_default=is_default,
        is_active=True
    )
    db.add(model_record)
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 上传模型：{model_type}/{version}")
    
    return ResponseModel(
        code=200,
        message="模型上传成功",
        data={
            "model_id": model_record.model_id,
            "model_type": model_record.model_type,
            "name": model_record.name,
            "version": model_record.version,
            "is_default": model_record.is_default
        }
    )


@router.put("/{model_id}/default", response_model=ResponseModel)
async def set_default_model(
    model_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    切换默认模型
    
    将指定模型设为其类型的默认模型。
    """
    result = await db.execute(
        select(ModelRegistry).where(ModelRegistry.model_id == model_id)
    )
    model = result.scalar_one_or_none()
    
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 6001, "message": "模型不存在"}
        )
    
    await db.execute(
        update(ModelRegistry)
        .where(ModelRegistry.model_type == model.model_type)
        .values(is_default=False)
    )
    
    model.is_default = True
    model.updated_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 设置默认模型：{model_id}")
    
    return ResponseModel(
        code=200,
        message="默认模型已切换"
    )


@router.get("/{model_type}/accuracy", response_model=ResponseModel)
async def get_model_accuracy(
    model_type: str,
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取模型准确率统计
    
    基于用户纠正数据计算模型准确率。
    """
    if model_type not in VALID_MODEL_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 6004, "message": "无效的模型类型"}
        )
    
    inference_conditions = [ModelInference.model_type == model_type]
    if start_date:
        inference_conditions.append(ModelInference.created_at >= start_date)
    if end_date:
        inference_conditions.append(ModelInference.created_at <= end_date)
    
    total_inferences_result = await db.execute(
        select(func.count()).select_from(ModelInference).where(*inference_conditions)
    )
    total_samples = total_inferences_result.scalar() or 0
    
    field_mapping = {
        "brand": "brand",
        "classifier": "shoe_type",
        "material": "material",
        "color": "color",
        "yolo": "shoe_type"
    }
    
    correction_field = field_mapping.get(model_type, model_type)
    
    correction_conditions = [UserCorrection.field_name == correction_field]
    if start_date:
        correction_conditions.append(UserCorrection.created_at >= start_date)
    if end_date:
        correction_conditions.append(UserCorrection.created_at <= end_date)
    
    corrections_result = await db.execute(
        select(func.count()).select_from(UserCorrection).where(*correction_conditions)
    )
    total_corrections = corrections_result.scalar() or 0
    
    overall_accuracy = 0.0
    if total_samples > 0:
        overall_accuracy = 1.0 - (total_corrections / total_samples)
        overall_accuracy = max(0.0, min(1.0, overall_accuracy))
    
    by_category = []
    if model_type == "brand":
        brand_inferences = await db.execute(
            select(
                ModelInference.result_value,
                func.count().label('count')
            )
            .where(*inference_conditions)
            .group_by(ModelInference.result_value)
            .order_by(desc('count'))
            .limit(10)
        )
        
        for row in brand_inferences:
            brand_name = row.result_value
            brand_samples = row.count
            
            brand_corrections = await db.execute(
                select(func.count()).select_from(UserCorrection).where(
                    UserCorrection.field_name == "brand",
                    UserCorrection.original_ai_value == brand_name,
                    *correction_conditions[1:] if len(correction_conditions) > 1 else []
                )
            )
            brand_correction_count = brand_corrections.scalar() or 0
            
            brand_accuracy = 1.0 - (brand_correction_count / brand_samples) if brand_samples > 0 else 0.0
            brand_accuracy = max(0.0, min(1.0, brand_accuracy))
            
            by_category.append({
                "category": brand_name,
                "accuracy": round(brand_accuracy, 4),
                "samples": brand_samples
            })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "model_type": model_type,
            "overall_accuracy": round(overall_accuracy, 4),
            "total_samples": total_samples,
            "total_corrections": total_corrections,
            "by_category": by_category
        }
    )


@router.put("/{model_id}", response_model=ResponseModel)
async def update_model(
    model_id: str,
    update_data: ModelRegistryUpdate,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    更新模型信息
    
    更新模型的名称、描述、状态等信息。
    """
    result = await db.execute(
        select(ModelRegistry).where(ModelRegistry.model_id == model_id)
    )
    model = result.scalar_one_or_none()
    
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 6001, "message": "模型不存在"}
        )
    
    if update_data.name is not None:
        model.name = update_data.name
    if update_data.description is not None:
        model.description = update_data.description
    if update_data.is_active is not None:
        model.is_active = update_data.is_active
    if update_data.accuracy is not None:
        model.accuracy = update_data.accuracy
    if update_data.config is not None:
        model.config = update_data.config
    
    model.updated_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 更新模型：{model_id}")
    
    return ResponseModel(
        code=200,
        message="模型更新成功"
    )


@router.delete("/{model_id}", response_model=ResponseModel)
async def delete_model(
    model_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    删除模型
    
    从系统中删除模型记录（软删除，仅标记为不启用）。
    """
    result = await db.execute(
        select(ModelRegistry).where(ModelRegistry.model_id == model_id)
    )
    model = result.scalar_one_or_none()
    
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 6001, "message": "模型不存在"}
        )
    
    model.is_active = False
    model.is_default = False
    model.updated_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 删除模型：{model_id}")
    
    return ResponseModel(
        code=200,
        message="模型已删除"
    )
