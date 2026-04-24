"""
管理后台 - 用户管理模块路由

本模块实现用户管理相关的所有接口：
1. 获取用户列表
2. 禁用/启用用户
3. 删除用户
"""

import logging
from datetime import datetime
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_

from app.database import get_db
from app.models.user import User
from app.models.detection_task import DetectionTask
from app.schemas.common import ResponseModel
from app.dependencies import get_current_admin, get_current_superuser


router = APIRouter()

logger = logging.getLogger(__name__)


class UserStatusUpdate(BaseModel):
    """用户状态更新请求模型"""
    is_active: bool


class UserRoleUpdate(BaseModel):
    """用户角色更新请求模型"""
    role: int


class UserErrorCode:
    """用户相关错误码"""
    USER_NOT_FOUND = (9001, "用户不存在")
    CANNOT_MODIFY_SELF = (9002, "不能修改自己的状态")
    CANNOT_DELETE_SELF = (9003, "不能删除自己")
    CANNOT_MODIFY_ADMIN = (9004, "无权修改管理员账户")
    CANNOT_DELETE_ADMIN = (9005, "无权删除管理员账户")
    INVALID_ROLE = (9006, "无效的角色值")


@router.get("", response_model=ResponseModel)
async def get_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词（用户名/邮箱）"),
    role: Optional[int] = Query(None, description="角色筛选：1-用户/2-管理员/3-超级管理员"),
    is_active: Optional[bool] = Query(None, description="状态筛选"),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户列表
    
    管理员查看所有用户，支持搜索和筛选。
    """
    conditions = []
    
    if keyword:
        conditions.append(
            or_(
                User.username.ilike(f"%{keyword}%"),
                User.email.ilike(f"%{keyword}%")
            )
        )
    
    if role is not None:
        if role not in [1, 2, 3]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": 9006, "message": "无效的角色值"}
            )
        conditions.append(User.role == role)
    
    if is_active is not None:
        conditions.append(User.is_active == is_active)
    
    count_query = select(func.count()).select_from(User)
    for condition in conditions:
        count_query = count_query.where(condition)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = select(User)
    if conditions:
        query = query.where(*conditions)
    query = query.order_by(desc(User.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    user_ids = [u.user_id for u in users]
    detection_counts = await db.execute(
        select(
            DetectionTask.user_id,
            func.count().label('count')
        ).where(DetectionTask.user_id.in_(user_ids))
        .group_by(DetectionTask.user_id)
    )
    detection_count_map = {row.user_id: row.count for row in detection_counts}
    
    items = []
    for user in users:
        role_name = "user"
        if user.role == 2:
            role_name = "admin"
        elif user.role == 3:
            role_name = "superadmin"
        
        items.append({
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "nickname": user.nickname,
            "role": role_name,
            "role_value": user.role,
            "is_active": user.is_active,
            "detection_count": detection_count_map.get(user.user_id, 0),
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
            "created_at": user.created_at.isoformat() if user.created_at else None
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


@router.get("/{user_id}", response_model=ResponseModel)
async def get_user_detail(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户详情
    
    管理员查看指定用户的详细信息。
    """
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 9001, "message": "用户不存在"}
        )
    
    total_detections = await db.execute(
        select(func.count()).select_from(DetectionTask).where(
            DetectionTask.user_id == user_id
        )
    )
    detection_count = total_detections.scalar() or 0
    
    completed_detections = await db.execute(
        select(func.count()).select_from(DetectionTask).where(
            DetectionTask.user_id == user_id,
            DetectionTask.task_status == "completed"
        )
    )
    completed_count = completed_detections.scalar() or 0
    
    role_name = "user"
    if user.role == 2:
        role_name = "admin"
    elif user.role == 3:
        role_name = "superadmin"
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "phone": user.phone,
            "role": role_name,
            "role_value": user.role,
            "is_active": user.is_active,
            "stats": {
                "total_detections": detection_count,
                "completed_detections": completed_count
            },
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None
        }
    )


@router.patch("/{user_id}/status", response_model=ResponseModel)
async def update_user_status(
    user_id: str,
    status_data: UserStatusUpdate,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    禁用/启用用户
    
    管理员修改用户的激活状态。
    """
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 9001, "message": "用户不存在"}
        )
    
    if user.user_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 9002, "message": "不能修改自己的状态"}
        )
    
    if user.role >= current_user.role and current_user.role != 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 9004, "message": "无权修改同级或更高级管理员账户"}
        )
    
    user.is_active = status_data.is_active
    user.updated_at = datetime.utcnow()
    await db.commit()
    
    action = "启用" if status_data.is_active else "禁用"
    logger.info(f"管理员 {current_user.user_id} {action}用户：{user_id}")
    
    return ResponseModel(
        code=200,
        message="用户状态已更新"
    )


@router.patch("/{user_id}/role", response_model=ResponseModel)
async def update_user_role(
    user_id: str,
    role_data: UserRoleUpdate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    修改用户角色
    
    超级管理员修改用户的角色。
    """
    if role_data.role not in [1, 2, 3]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 9006, "message": "无效的角色值"}
        )
    
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 9001, "message": "用户不存在"}
        )
    
    if user.user_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 9002, "message": "不能修改自己的角色"}
        )
    
    old_role = user.role
    user.role = role_data.role
    user.updated_at = datetime.utcnow()
    await db.commit()
    
    role_names = {1: "普通用户", 2: "管理员", 3: "超级管理员"}
    logger.info(
        f"超级管理员 {current_user.user_id} 修改用户 {user_id} 角色："
        f"{role_names.get(old_role, old_role)} -> {role_names.get(role_data.role, role_data.role)}"
    )
    
    return ResponseModel(
        code=200,
        message="用户角色已更新"
    )


@router.delete("/{user_id}", response_model=ResponseModel)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    删除用户
    
    超级管理员删除用户账户。
    """
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 9001, "message": "用户不存在"}
        )
    
    if user.user_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 9003, "message": "不能删除自己"}
        )
    
    if user.role == 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 9005, "message": "不能删除超级管理员账户"}
        )
    
    await db.delete(user)
    await db.commit()
    
    logger.info(f"超级管理员 {current_user.user_id} 删除用户：{user_id}")
    
    return ResponseModel(
        code=200,
        message="用户已删除"
    )
