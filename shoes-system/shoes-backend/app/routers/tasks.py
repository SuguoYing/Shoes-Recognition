"""
管理后台 - 任务管理模块路由

本模块实现任务管理相关的所有接口：
1. 获取所有任务列表
2. 查看LLM原始输入
3. 重试失败任务
"""

import logging
from datetime import datetime
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.database import get_db
from app.models.user import User
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.models.llm_suggestion import LLMSuggestion
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin


router = APIRouter()

logger = logging.getLogger(__name__)


class TaskErrorCode:
    """任务相关错误码"""
    TASK_NOT_FOUND = (8001, "任务不存在")
    TASK_NOT_FAILED = (8002, "任务未失败，无法重试")
    TASK_ALREADY_COMPLETED = (8003, "任务已完成")


@router.get("", response_model=ResponseModel)
async def get_all_tasks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status_filter: Optional[str] = Query(None, alias="status", description="状态筛选"),
    user_id: Optional[str] = Query(None, description="用户ID筛选"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取所有任务列表
    
    管理员查看所有用户的检测任务，支持多条件筛选。
    """
    conditions = []
    
    if status_filter:
        valid_statuses = ["pending", "processing", "completed", "failed", "cancelled"]
        if status_filter not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": 8000, "message": "无效的状态筛选"}
            )
        conditions.append(DetectionTask.task_status == status_filter)
    
    if user_id:
        conditions.append(DetectionTask.user_id == user_id)
    
    if start_date:
        conditions.append(DetectionTask.created_at >= start_date)
    if end_date:
        conditions.append(DetectionTask.created_at <= end_date)
    
    count_query = select(func.count()).select_from(DetectionTask)
    for condition in conditions:
        count_query = count_query.where(condition)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = select(DetectionTask)
    if conditions:
        query = query.where(*conditions)
    query = query.order_by(desc(DetectionTask.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    user_ids = list(set(task.user_id for task in tasks))
    users_result = await db.execute(
        select(User).where(User.user_id.in_(user_ids))
    )
    users = {u.user_id: u for u in users_result.scalars().all()}
    
    items = []
    for task in tasks:
        user = users.get(task.user_id)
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
                    "shoe_type": instance.final_shoe_type,
                    "brand": instance.final_brand,
                    "confidence": float(instance.combined_confidence) if instance.combined_confidence else 0.0
                }
        
        items.append({
            "task_id": task.task_id,
            "status": task.task_status,
            "progress": task.stage_progress,
            "thumbnail_url": f"/api/images/{task.original_image_id}",
            "primary_shoe": primary_shoe,
            "processing_time_ms": task.total_processing_ms,
            "error_code": task.error_code,
            "error_message": task.error_message,
            "user": {
                "user_id": user.user_id if user else task.user_id,
                "username": user.username if user else "未知用户",
                "email": user.email if user else None
            } if user else None,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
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


@router.get("/{task_id}", response_model=ResponseModel)
async def get_task_detail(
    task_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取任务详情
    
    管理员查看指定任务的详细信息。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "任务不存在"}
        )
    
    user_result = await db.execute(
        select(User).where(User.user_id == task.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    instances_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.task_id == task_id)
    )
    instances = instances_result.scalars().all()
    
    shoes = []
    for instance in instances:
        shoes.append({
            "instance_id": instance.instance_id,
            "sequence": instance.sequence_num,
            "is_primary": instance.is_primary,
            "shoe_type": instance.final_shoe_type,
            "brand": instance.final_brand,
            "material": instance.final_material,
            "color": instance.final_color,
            "dirt_level": instance.final_dirt_level,
            "confidence": float(instance.combined_confidence) if instance.combined_confidence else 0.0,
            "correction_count": instance.correction_count
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "task_id": task.task_id,
            "status": task.task_status,
            "progress": task.stage_progress,
            "current_stage": task.current_stage,
            "yolo_model_version": task.yolo_model_version,
            "total_shoes_detected": task.total_shoes_detected,
            "total_processing_ms": task.total_processing_ms,
            "error_code": task.error_code,
            "error_message": task.error_message,
            "client_info": task.client_info,
            "user": {
                "user_id": user.user_id if user else task.user_id,
                "username": user.username if user else "未知用户",
                "email": user.email if user else None,
                "role": user.role if user else None
            } if user else None,
            "shoes": shoes,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "started_at": task.started_at.isoformat() if task.started_at else None,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        }
    )


@router.get("/{task_id}/llm-input", response_model=ResponseModel)
async def get_llm_input(
    task_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    查看LLM原始输入
    
    管理员查看任务的LLM输入上下文和原始响应，用于调试和分析。
    """
    task_result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = task_result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "任务不存在"}
        )
    
    instance_result = await db.execute(
        select(ShoeInstance).where(
            ShoeInstance.task_id == task_id,
            ShoeInstance.is_primary == True
        )
    )
    primary_instance = instance_result.scalar_one_or_none()
    
    llm_suggestion = None
    if primary_instance:
        suggestion_result = await db.execute(
            select(LLMSuggestion).where(LLMSuggestion.instance_id == primary_instance.instance_id)
        )
        llm_suggestion = suggestion_result.scalar_one_or_none()
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "task_id": task.task_id,
            "llm_input_context": llm_suggestion.llm_input_context if llm_suggestion else None,
            "raw_response": llm_suggestion.raw_llm_response if llm_suggestion else None,
            "llm_model": llm_suggestion.llm_model if llm_suggestion else None,
            "input_token_count": llm_suggestion.input_token_count if llm_suggestion else None,
            "output_token_count": llm_suggestion.output_token_count if llm_suggestion else None,
            "content_markdown": llm_suggestion.content_markdown if llm_suggestion else None
        }
    )


@router.post("/{task_id}/retry", response_model=ResponseModel)
async def retry_failed_task(
    task_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    重试失败任务
    
    重新提交失败的任务进行处理。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "任务不存在"}
        )
    
    if task.task_status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 8003, "message": "任务已完成，无法重试"}
        )
    
    if task.task_status not in ["failed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 8002, "message": "任务未失败，无法重试"}
        )
    
    task.task_status = "pending"
    task.current_stage = "upload"
    task.stage_progress = 10
    task.error_code = None
    task.error_message = None
    task.started_at = None
    task.completed_at = None
    await db.commit()
    
    from app.routers.detection import process_detection_task
    background_tasks.add_task(process_detection_task, task_id)
    
    logger.info(f"管理员 {current_user.user_id} 重试任务：{task_id}")
    
    return ResponseModel(
        code=200,
        message="任务已重新提交",
        data={
            "task_id": task.task_id,
            "status": "pending"
        }
    )


@router.post("/{task_id}/cancel", response_model=ResponseModel)
async def cancel_task(
    task_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    取消任务
    
    管理员强制取消正在进行的任务。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "任务不存在"}
        )
    
    if task.task_status in ["completed", "failed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 8000, "message": "任务已结束，无法取消"}
        )
    
    task.task_status = "cancelled"
    task.completed_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 取消任务：{task_id}")
    
    return ResponseModel(
        code=200,
        message="任务已取消"
    )


@router.delete("/{task_id}", response_model=ResponseModel)
async def delete_task(
    task_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    删除任务
    
    管理员删除任务记录（软删除，仅标记状态）。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "任务不存在"}
        )
    
    if task.task_status == "processing":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 8000, "message": "任务正在处理中，请先取消"}
        )
    
    await db.delete(task)
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 删除任务：{task_id}")
    
    return ResponseModel(
        code=200,
        message="任务已删除"
    )
