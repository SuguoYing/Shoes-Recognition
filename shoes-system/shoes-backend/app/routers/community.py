"""
社区模块路由

本模块实现社区相关的所有接口：
1. 获取社区公开检测列表
"""

import logging
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.database import get_db
from app.models.user import User
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.schemas.common import ResponseModel
from app.dependencies import get_current_user


router = APIRouter()

logger = logging.getLogger(__name__)


@router.get("", response_model=ResponseModel)
async def get_community_detections(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    shoe_type: Optional[str] = Query(None, description="鞋类类型筛选"),
    brand: Optional[str] = Query(None, description="品牌筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取社区公开检测列表
    
    分页获取所有用户公开的检测记录，支持类型、品牌和关键词筛选。
    """
    conditions = [
        DetectionTask.is_public == True,
        DetectionTask.task_status == "completed"
    ]
    
    count_query = select(func.count()).select_from(DetectionTask)
    for condition in conditions:
        count_query = count_query.where(condition)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = select(DetectionTask).where(*conditions)
    query = query.order_by(desc(DetectionTask.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    items = []
    for task in tasks:
        primary_shoe = None
        user_info = None
        
        if task.total_shoes_detected > 0:
            instance_result = await db.execute(
                select(ShoeInstance).where(
                    ShoeInstance.task_id == task.task_id,
                    ShoeInstance.is_primary == True
                )
            )
            instance = instance_result.scalar_one_or_none()
            
            if instance:
                if shoe_type and instance.final_shoe_type != shoe_type:
                    continue
                if brand and instance.final_brand != brand:
                    continue
                
                primary_shoe = {
                    "instance_id": instance.instance_id,
                    "shoe_type": instance.final_shoe_type,
                    "brand": instance.final_brand,
                    "material": instance.final_material,
                    "color": instance.final_color,
                    "dirt_level": instance.final_dirt_level,
                    "confidence": float(instance.combined_confidence) if instance.combined_confidence else 0.0
                }
        
        user_result = await db.execute(
            select(User).where(User.user_id == task.user_id)
        )
        user = user_result.scalar_one_or_none()
        if user:
            user_info = {
                "user_id": user.user_id,
                "username": user.username,
                "nickname": user.nickname,
                "avatar_url": user.avatar_url
            }
        
        items.append({
            "task_id": task.task_id,
            "thumbnail_url": f"/api/images/{task.original_image_id}",
            "primary_shoe": primary_shoe,
            "user_info": user_info,
            "total_shoes_detected": task.total_shoes_detected,
            "created_at": task.created_at.isoformat() if task.created_at else None
        })
    
    total_pages = ceil(total / page_size) if total > 0 else 1
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    )
