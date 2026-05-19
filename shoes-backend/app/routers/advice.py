"""
洗涤建议模块路由

本模块实现洗涤建议相关的所有接口：
1. 获取洗涤方案详情（通过 suggestion_id）
2. 获取洗涤建议列表
3. 获取推荐方案
"""

import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.database import get_db
from app.models.user import User
from app.models.llm_suggestion import LLMSuggestion
from app.models.shoe_instance import ShoeInstance
from app.models.detection_task import DetectionTask
from app.schemas.common import ResponseModel
from app.dependencies import get_current_user, get_current_user_optional


router = APIRouter()

logger = logging.getLogger(__name__)


class AdviceErrorCode:
    """洗涤建议相关错误码"""
    PLAN_NOT_FOUND = (6001, "洗涤方案不存在")
    NO_PERMISSION = (6002, "无权访问该方案")


@router.get("/plan/{plan_id}", response_model=ResponseModel)
async def get_plan_by_id(
    plan_id: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取洗涤方案详情

    支持通过 suggestion_id 或 instance_id 获取洗涤方案。
    """
    suggestion = None
    
    result = await db.execute(
        select(LLMSuggestion).where(LLMSuggestion.suggestion_id == plan_id)
    )
    suggestion = result.scalar_one_or_none()
    
    if not suggestion:
        instance_result = await db.execute(
            select(ShoeInstance).where(ShoeInstance.instance_id == plan_id)
        )
        instance = instance_result.scalar_one_or_none()
        
        if instance:
            suggestion_result = await db.execute(
                select(LLMSuggestion).where(LLMSuggestion.instance_id == instance.instance_id)
            )
            suggestion = suggestion_result.scalar_one_or_none()

    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": AdviceErrorCode.PLAN_NOT_FOUND[0], "message": AdviceErrorCode.PLAN_NOT_FOUND[1]}
        )

    # 获取关联的鞋实例和任务信息
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == suggestion.instance_id)
    )
    instance = instance_result.scalar_one_or_none()

    task = None
    if instance:
        task_result = await db.execute(
            select(DetectionTask).where(DetectionTask.task_id == instance.task_id)
        )
        task = task_result.scalar_one_or_none()

    # 如果用户已登录，进行权限检查
    if current_user and task and task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": AdviceErrorCode.NO_PERMISSION[0], "message": AdviceErrorCode.NO_PERMISSION[1]}
        )

    # 解析 content_markdown 获取洗涤步骤
    steps = _parse_washing_steps(suggestion.content_markdown)

    # 构建响应数据
    data = {
        "planId": suggestion.suggestion_id,
        "name": instance.final_shoe_type if instance else "未知鞋型",
        "category": instance.final_shoe_type if instance else "未知类别",
        "material": instance.final_material if instance else "未知材质",
        "brand": instance.final_brand if instance else "未知品牌",
        "color": instance.final_color if instance else "未知颜色",
        "dirtLevel": instance.final_dirt_level if instance else "unknown",
        "difficultyLevel": suggestion.difficulty_level,
        "estimatedTime": suggestion.estimated_time,
        "estimatedCost": float(suggestion.estimated_cost) if suggestion.estimated_cost else 0,
        "contentMarkdown": suggestion.content_markdown,
        "steps": steps,
        "llmModel": suggestion.llm_model,
        "inputTokens": suggestion.input_token_count,
        "outputTokens": suggestion.output_token_count,
        "createdAt": suggestion.created_at.isoformat() if suggestion.created_at else None,
    }

    return ResponseModel(
        code=200,
        message="获取成功",
        data=data
    )


def _parse_washing_steps(content_markdown: Optional[str]) -> List[dict]:
    """
    解析 Markdown 内容，提取洗涤步骤

    将 Markdown 格式的洗涤方案解析为结构化的步骤列表。
    """
    if not content_markdown:
        return []

    steps = []
    lines = content_markdown.split('\n')
    current_step = None
    step_order = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 检测步骤标题（例如："### 步骤1：预处理" 或 "**步骤1**：")
        if line.startswith('### ') or line.startswith('**'):
            if current_step:
                steps.append(current_step)

            step_order += 1
            title = line.replace('### ', '').replace('**', '').replace('：', ':').split(':')[0]
            current_step = {
                "order": step_order,
                "title": title,
                "description": "",
                "tips": []
            }
        elif line.startswith('- ') or line.startswith('* '):
            # 列表项作为提示
            if current_step:
                tip = line[2:].strip()
                if tip:
                    current_step["tips"].append(tip)
        elif current_step and not line.startswith('#'):
            # 普通文本作为描述
            if current_step["description"]:
                current_step["description"] += " " + line
            else:
                current_step["description"] = line

    if current_step:
        steps.append(current_step)

    # 如果没有解析到步骤，返回默认步骤
    if not steps and content_markdown:
        steps = [{
            "order": 1,
            "title": "洗涤建议",
            "description": content_markdown[:200] + "..." if len(content_markdown) > 200 else content_markdown,
            "tips": []
        }]

    return steps


@router.get("/washing", response_model=ResponseModel)
async def get_washing_advice(
    category: Optional[str] = Query(None, description="鞋型类别"),
    material: Optional[str] = Query(None, description="材质"),
    dirt_level: Optional[str] = Query(None, description="脏污程度"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取洗涤建议

    根据鞋型、材质、脏污程度等参数获取洗涤建议。
    """
    # TODO: 实现基于参数的洗涤建议查询
    # 目前返回通用建议

    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "general_advice": "建议根据鞋子的材质和脏污程度选择合适的清洗方式",
            "category": category,
            "material": material,
            "dirt_level": dirt_level
        }
    )


@router.get("/recommend", response_model=ResponseModel)
async def get_recommend_plans(
    limit: int = Query(5, ge=1, le=20, description="推荐数量"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取推荐洗涤方案

    返回热门的洗涤方案推荐列表。
    """
    # 查询最新的洗涤方案
    result = await db.execute(
        select(LLMSuggestion)
        .order_by(desc(LLMSuggestion.created_at))
        .limit(limit)
    )
    suggestions = result.scalars().all()

    plans = []
    for suggestion in suggestions:
        # 获取关联的鞋实例信息
        instance_result = await db.execute(
            select(ShoeInstance).where(ShoeInstance.instance_id == suggestion.instance_id)
        )
        instance = instance_result.scalar_one_or_none()

        plans.append({
            "planId": suggestion.suggestion_id,
            "name": instance.final_shoe_type if instance else "未知鞋型",
            "category": instance.final_shoe_type if instance else "未知类别",
            "difficultyLevel": suggestion.difficulty_level,
            "estimatedTime": suggestion.estimated_time,
            "estimatedCost": float(suggestion.estimated_cost) if suggestion.estimated_cost else 0,
            "preview": suggestion.content_markdown[:100] + "..." if suggestion.content_markdown and len(suggestion.content_markdown) > 100 else suggestion.content_markdown,
        })

    return ResponseModel(
        code=200,
        message="获取成功",
        data=plans
    )
