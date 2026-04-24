"""
管理后台 - 建议内容管理模块路由

本模块实现LLM建议内容管理相关的所有接口：
1. 获取建议内容列表
2. 查看建议详情
3. 更新建议内容
4. 删除建议内容
"""

import logging
from datetime import datetime
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_

from app.database import get_db
from app.models.llm_suggestion import LLMSuggestion
from app.models.shoe_instance import ShoeInstance
from app.models.user import User
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin


router = APIRouter()

logger = logging.getLogger(__name__)


class SuggestionUpdate(BaseModel):
    """更新建议内容请求模型"""
    content_markdown: Optional[str] = Field(None, description="建议内容(Markdown格式)")
    difficulty_level: Optional[str] = Field(None, description="难度等级: easy/medium/hard")
    estimated_time: Optional[int] = Field(None, description="预计时间(分钟)")
    estimated_cost: Optional[float] = Field(None, description="预计花费")


@router.get("", response_model=ResponseModel)
async def get_suggestions(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    difficulty: Optional[str] = Query(None, description="难度筛选"),
    llm_model: Optional[str] = Query(None, description="模型筛选"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取建议内容列表
    
    支持搜索和筛选的LLM建议内容列表查询。
    """
    conditions = []
    
    if keyword:
        conditions.append(
            or_(
                LLMSuggestion.content_markdown.ilike(f"%{keyword}%"),
            )
        )
    
    if difficulty:
        conditions.append(LLMSuggestion.difficulty_level == difficulty)
    
    if llm_model:
        conditions.append(LLMSuggestion.llm_model == llm_model)
    
    # 计算总数
    count_query = select(func.count()).select_from(LLMSuggestion)
    if conditions:
        count_query = count_query.where(*conditions)
    
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # 分页查询
    query = select(LLMSuggestion).order_by(desc(LLMSuggestion.created_at))
    if conditions:
        query = query.where(*conditions)
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    suggestions = result.scalars().all()
    
    # 获取关联的鞋实例信息
    instance_ids = [s.instance_id for s in suggestions if s.instance_id]
    instances_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id.in_(instance_ids))
    )
    instances = {i.instance_id: i for i in instances_result.scalars().all()}
    
    items = []
    for suggestion in suggestions:
        instance = instances.get(suggestion.instance_id)
        items.append({
            "suggestion_id": suggestion.suggestion_id,
            "instance_id": suggestion.instance_id,
            "shoe_type": instance.final_shoe_type if instance else "未知",
            "brand": instance.final_brand if instance else None,
            "material": instance.final_material if instance else None,
            "difficulty_level": suggestion.difficulty_level or "medium",
            "estimated_time": suggestion.estimated_time or 30,
            "estimated_cost": float(suggestion.estimated_cost) if suggestion.estimated_cost else 0.0,
            "content_preview": suggestion.content_markdown[:200] + "..." if suggestion.content_markdown and len(suggestion.content_markdown) > 200 else suggestion.content_markdown,
            "llm_model": suggestion.llm_model,
            "input_token_count": suggestion.input_token_count,
            "output_token_count": suggestion.output_token_count,
            "created_at": suggestion.created_at.isoformat() if suggestion.created_at else None,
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


@router.get("/{suggestion_id}", response_model=ResponseModel)
async def get_suggestion_detail(
    suggestion_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取建议内容详情
    
    查看指定建议内容的完整信息。
    """
    result = await db.execute(
        select(LLMSuggestion).where(LLMSuggestion.suggestion_id == suggestion_id)
    )
    suggestion = result.scalar_one_or_none()
    
    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "建议内容不存在"}
        )
    
    # 获取关联的鞋实例
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == suggestion.instance_id)
    )
    instance = instance_result.scalar_one_or_none()
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "suggestion_id": suggestion.suggestion_id,
            "instance_id": suggestion.instance_id,
            "shoe_info": {
                "shoe_type": instance.final_shoe_type if instance else None,
                "brand": instance.final_brand if instance else None,
                "material": instance.final_material if instance else None,
                "color": instance.final_color if instance else None,
                "dirt_level": instance.final_dirt_level if instance else None,
            } if instance else None,
            "difficulty_level": suggestion.difficulty_level,
            "estimated_time": suggestion.estimated_time,
            "estimated_cost": float(suggestion.estimated_cost) if suggestion.estimated_cost else None,
            "content_markdown": suggestion.content_markdown,
            "llm_input_context": suggestion.llm_input_context,
            "raw_llm_response": suggestion.raw_llm_response,
            "llm_model": suggestion.llm_model,
            "input_token_count": suggestion.input_token_count,
            "output_token_count": suggestion.output_token_count,
            "created_at": suggestion.created_at.isoformat() if suggestion.created_at else None,
        }
    )


@router.put("/{suggestion_id}", response_model=ResponseModel)
async def update_suggestion(
    suggestion_id: str,
    data: SuggestionUpdate,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    更新建议内容
    
    更新指定建议内容的信息。
    """
    result = await db.execute(
        select(LLMSuggestion).where(LLMSuggestion.suggestion_id == suggestion_id)
    )
    suggestion = result.scalar_one_or_none()
    
    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "建议内容不存在"}
        )
    
    # 更新字段
    if data.content_markdown is not None:
        suggestion.content_markdown = data.content_markdown
    if data.difficulty_level is not None:
        suggestion.difficulty_level = data.difficulty_level
    if data.estimated_time is not None:
        suggestion.estimated_time = data.estimated_time
    if data.estimated_cost is not None:
        suggestion.estimated_cost = data.estimated_cost
    
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 更新建议内容：{suggestion_id}")
    
    return ResponseModel(
        code=200,
        message="更新成功",
        data={"suggestion_id": suggestion_id}
    )


@router.delete("/{suggestion_id}", response_model=ResponseModel)
async def delete_suggestion(
    suggestion_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    删除建议内容
    
    删除指定的建议内容。
    """
    result = await db.execute(
        select(LLMSuggestion).where(LLMSuggestion.suggestion_id == suggestion_id)
    )
    suggestion = result.scalar_one_or_none()
    
    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 8001, "message": "建议内容不存在"}
        )
    
    await db.delete(suggestion)
    await db.commit()
    
    logger.info(f"管理员 {current_user.user_id} 删除建议内容：{suggestion_id}")
    
    return ResponseModel(
        code=200,
        message="删除成功",
        data=None
    )


@router.get("/models/list", response_model=ResponseModel)
async def get_llm_models(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取LLM模型列表
    
    返回系统中使用过的所有LLM模型列表，用于筛选。
    """
    result = await db.execute(
        select(LLMSuggestion.llm_model).distinct().where(
            LLMSuggestion.llm_model.isnot(None)
        )
    )
    models = [m for m in result.scalars().all() if m]
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=models
    )
