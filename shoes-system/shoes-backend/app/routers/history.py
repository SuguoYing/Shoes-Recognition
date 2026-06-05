"""
检测历史模块路由

本模块实现检测历史相关的所有接口：
1. 获取检测历史列表
2. 切换任务公开/私人状态
"""

import logging
from datetime import datetime
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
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
async def get_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    status_filter: Optional[str] = Query(None, alias="status", description="状态筛选"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取检测历史
    
    分页获取用户的检测历史记录，支持状态和日期筛选。
    """
    conditions = [DetectionTask.user_id == current_user.user_id]
    
    if status_filter:
        if status_filter not in ["pending", "processing", "completed", "failed", "cancelled"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": 4000, "message": "状态筛选参数无效"}
            )
        conditions.append(DetectionTask.task_status == status_filter)
    
    if start_date:
        conditions.append(DetectionTask.created_at >= start_date)
    if end_date:
        conditions.append(DetectionTask.created_at <= end_date)
    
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
        if task.total_shoes_detected > 0:
            instance_result = await db.execute(
                select(ShoeInstance).where(
                    ShoeInstance.task_id == task.task_id,
                    ShoeInstance.is_primary == True
                )
            )
            instance = instance_result.scalar_one_or_none()
            if instance:
                primary_shoe = {
                    "instance_id": instance.instance_id,
                    "shoe_type": instance.final_shoe_type,
                    "brand": instance.final_brand,
                    "confidence": float(instance.combined_confidence) if instance.combined_confidence else 0.0
                }
        
        items.append({
            "task_id": task.task_id,
            "status": task.task_status,
            "thumbnail_url": f"/api/images/{task.original_image_id}",
            "primary_shoe": primary_shoe,
            "is_public": task.is_public,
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


@router.patch("/{task_id}/visibility", response_model=ResponseModel)
async def toggle_task_visibility(
    task_id: str,
    is_public: bool = Query(..., description="是否公开"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    切换任务公开/私人状态
    
    设置检测任务是否公开到社区。
    """
    result = await db.execute(
        select(DetectionTask).where(
            DetectionTask.task_id == task_id,
            DetectionTask.user_id == current_user.user_id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    task.is_public = is_public
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 将任务 {task_id} 设置为{'公开' if is_public else '私人'}")
    
    return ResponseModel(
        code=200,
        message=f"已设置为{'公开' if is_public else '私人'}",
        data={"is_public": is_public}
    )
