"""
管理后台 - 数据统计模块路由

本模块实现数据统计相关的所有接口：
1. 系统概览
2. 检测趋势
3. 用户纠正分析
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_, or_

from app.database import get_db
from app.models.user import User
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.models.model_inference import ModelInference
from app.models.user_correction import UserCorrection
from app.models.llm_suggestion import LLMSuggestion
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin


router = APIRouter()

logger = logging.getLogger(__name__)


@router.get("", response_model=ResponseModel)
async def get_statistics(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    系统概览
    
    返回系统整体统计数据，包括用户、检测和性能指标。
    """
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    total_users = await db.execute(select(func.count()).select_from(User))
    total_users_count = total_users.scalar() or 0
    
    active_today = await db.execute(
        select(func.count()).select_from(User).where(User.last_login_at >= today)
    )
    active_today_count = active_today.scalar() or 0
    
    new_today = await db.execute(
        select(func.count()).select_from(User).where(User.created_at >= today)
    )
    new_today_count = new_today.scalar() or 0
    
    total_detections = await db.execute(select(func.count()).select_from(DetectionTask))
    total_detections_count = total_detections.scalar() or 0
    
    detections_today = await db.execute(
        select(func.count()).select_from(DetectionTask).where(DetectionTask.created_at >= today)
    )
    detections_today_count = detections_today.scalar() or 0
    
    completed_detections = await db.execute(
        select(func.count()).select_from(DetectionTask).where(
            DetectionTask.task_status == "completed"
        )
    )
    completed_count = completed_detections.scalar() or 0
    
    success_rate = 0.0
    if total_detections_count > 0:
        success_rate = completed_count / total_detections_count
    
    avg_processing = await db.execute(
        select(func.avg(DetectionTask.total_processing_ms)).where(
            DetectionTask.task_status == "completed",
            DetectionTask.total_processing_ms.isnot(None)
        )
    )
    avg_processing_ms = avg_processing.scalar() or 0
    avg_processing_ms = int(float(avg_processing_ms)) if avg_processing_ms else 0
    
    avg_llm = await db.execute(
        select(func.avg(LLMSuggestion.output_token_count)).where(
            LLMSuggestion.output_token_count.isnot(None)
        )
    )
    avg_llm_tokens = avg_llm.scalar() or 0
    avg_llm_ms = int(float(avg_llm_tokens) * 3) if avg_llm_tokens else 0
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "users": {
                "total": total_users_count,
                "active_today": active_today_count,
                "new_today": new_today_count
            },
            "detections": {
                "total": total_detections_count,
                "today": detections_today_count,
                "success_rate": round(success_rate, 4)
            },
            "performance": {
                "avg_processing_ms": avg_processing_ms,
                "avg_llm_ms": avg_llm_ms
            }
        }
    )


@router.get("/trends", response_model=ResponseModel)
async def get_trends(
    type: str = Query("day", description="类型：day/week/month"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    检测趋势
    
    返回指定时间范围内的检测趋势数据。
    """
    if type not in ["day", "week", "month"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 7001, "message": "无效的趋势类型"}
        )
    
    if not end_date:
        end_date = datetime.utcnow()
    
    if not start_date:
        if type == "day":
            start_date = end_date - timedelta(days=7)
        elif type == "week":
            start_date = end_date - timedelta(weeks=4)
        else:
            start_date = end_date - timedelta(days=30)
    
    conditions = [
        DetectionTask.created_at >= start_date,
        DetectionTask.created_at <= end_date
    ]
    
    detections = await db.execute(
        select(DetectionTask).where(*conditions)
    )
    detection_list = detections.scalars().all()
    
    users = await db.execute(
        select(User).where(
            User.created_at >= start_date,
            User.created_at <= end_date
        )
    )
    user_list = users.scalars().all()
    
    if type == "day":
        date_format = "%Y-%m-%d"
        def get_key(dt):
            return dt.strftime(date_format)
    elif type == "week":
        def get_key(dt):
            week_start = dt - timedelta(days=dt.weekday())
            return week_start.strftime("%Y-%m-%d")
    else:
        date_format = "%Y-%m"
        def get_key(dt):
            return dt.strftime(date_format)
    
    detection_by_date = defaultdict(int)
    user_by_date = defaultdict(set)
    
    for detection in detection_list:
        key = get_key(detection.created_at)
        detection_by_date[key] += 1
        user_by_date[key].add(detection.user_id)
    
    for user in user_list:
        key = get_key(user.created_at)
        if key not in user_by_date:
            user_by_date[key] = set()
    
    all_keys = sorted(set(detection_by_date.keys()) | set(user_by_date.keys()))
    
    data_points = []
    for key in all_keys:
        data_points.append({
            "date": key,
            "detections": detection_by_date.get(key, 0),
            "users": len(user_by_date.get(key, set()))
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "type": type,
            "data_points": data_points
        }
    )


@router.get("/corrections/analysis", response_model=ResponseModel)
async def get_corrections_analysis(
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    用户纠正分析
    
    分析用户纠正数据，计算各字段准确率和常见误分类。
    """
    conditions = []
    if start_date:
        conditions.append(UserCorrection.created_at >= start_date)
    if end_date:
        conditions.append(UserCorrection.created_at <= end_date)
    
    total_corrections_query = select(func.count()).select_from(UserCorrection)
    if conditions:
        total_corrections_query = total_corrections_query.where(*conditions)
    total_corrections_result = await db.execute(total_corrections_query)
    total_corrections = total_corrections_result.scalar() or 0
    
    by_field_query = select(
        UserCorrection.field_name,
        func.count().label('count')
    )
    if conditions:
        by_field_query = by_field_query.where(*conditions)
    by_field_query = by_field_query.group_by(UserCorrection.field_name)
    by_field_result = await db.execute(by_field_query)
    
    by_field = {}
    for row in by_field_result:
        field_name = row.field_name
        corrections_count = row.count
        
        inference_count_query = select(func.count()).select_from(ModelInference).where(
            ModelInference.model_type == field_name
        )
        if start_date:
            inference_count_query = inference_count_query.where(ModelInference.created_at >= start_date)
        if end_date:
            inference_count_query = inference_count_query.where(ModelInference.created_at <= end_date)
        
        inference_result = await db.execute(inference_count_query)
        inference_count = inference_result.scalar() or 0
        
        accuracy = 1.0
        if inference_count > 0:
            accuracy = max(0.0, 1.0 - (corrections_count / inference_count))
        
        by_field[field_name] = {
            "corrections": corrections_count,
            "accuracy": round(accuracy, 4)
        }
    
    misclassified_query = select(
        UserCorrection.original_ai_value,
        UserCorrection.user_corrected_value,
        func.count().label('count')
    )
    if conditions:
        misclassified_query = misclassified_query.where(*conditions)
    misclassified_query = misclassified_query.group_by(
        UserCorrection.original_ai_value,
        UserCorrection.user_corrected_value
    ).order_by(desc('count')).limit(10)
    
    misclassified_result = await db.execute(misclassified_query)
    
    top_misclassified = []
    for row in misclassified_result:
        top_misclassified.append({
            "from": row.original_ai_value,
            "to": row.user_corrected_value,
            "count": row.count
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "total_corrections": total_corrections,
            "by_field": by_field,
            "top_misclassified": top_misclassified
        }
    )


@router.get("/models/performance", response_model=ResponseModel)
async def get_models_performance(
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    模型性能统计
    
    返回各模型的推理次数和平均耗时。
    """
    conditions = []
    if start_date:
        conditions.append(ModelInference.created_at >= start_date)
    if end_date:
        conditions.append(ModelInference.created_at <= end_date)
    
    query = select(
        ModelInference.model_type,
        ModelInference.model_version,
        func.count().label('total_count'),
        func.avg(ModelInference.processing_ms).label('avg_ms'),
        func.avg(ModelInference.confidence).label('avg_confidence')
    )
    if conditions:
        query = query.where(*conditions)
    query = query.group_by(
        ModelInference.model_type,
        ModelInference.model_version
    ).order_by(ModelInference.model_type)
    
    result = await db.execute(query)
    
    models = []
    for row in result:
        models.append({
            "model_type": row.model_type,
            "model_version": row.model_version,
            "total_inferences": row.total_count,
            "avg_processing_ms": int(float(row.avg_ms)) if row.avg_ms else 0,
            "avg_confidence": round(float(row.avg_confidence), 4) if row.avg_confidence else 0
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=models
    )


@router.get("/users/activity", response_model=ResponseModel)
async def get_users_activity(
    days: int = Query(7, ge=1, le=30, description="统计天数"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    用户活跃度统计
    
    返回最近N天的用户活跃度数据。
    """
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    daily_logins = await db.execute(
        select(
            func.date(User.last_login_at).label('date'),
            func.count(func.distinct(User.user_id)).label('count')
        ).where(
            User.last_login_at >= start_date,
            User.last_login_at <= end_date
        ).group_by(func.date(User.last_login_at))
    )
    
    login_data = {}
    for row in daily_logins:
        if row.date:
            login_data[row.date.strftime("%Y-%m-%d")] = row.count
    
    daily_detections = await db.execute(
        select(
            func.date(DetectionTask.created_at).label('date'),
            func.count().label('count'),
            func.count(func.distinct(DetectionTask.user_id)).label('unique_users')
        ).where(
            DetectionTask.created_at >= start_date,
            DetectionTask.created_at <= end_date
        ).group_by(func.date(DetectionTask.created_at))
    )
    
    detection_data = {}
    for row in daily_detections:
        if row.date:
            detection_data[row.date.strftime("%Y-%m-%d")] = {
                "count": row.count,
                "unique_users": row.unique_users
            }
    
    data_points = []
    for i in range(days):
        date = (end_date - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d")
        data_points.append({
            "date": date,
            "logins": login_data.get(date, 0),
            "detections": detection_data.get(date, {}).get("count", 0),
            "active_users": detection_data.get(date, {}).get("unique_users", 0)
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "days": days,
            "data_points": data_points
        }
    )
