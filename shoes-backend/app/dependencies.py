"""
依赖注入模块

本模块提供 FastAPI 路由的依赖注入函数。
"""

import logging
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.core.security import decode_token


logger = logging.getLogger(__name__)
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    获取当前登录用户（必须认证）
    
    从请求头的 Authorization Bearer Token 中解析用户信息。
    """
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload or payload.get("type") != "access":
        logger.warning(f"Token无效: payload={payload}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": 1021, "message": "Token无效"},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        logger.warning(f"用户不存在: user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": 1022, "message": "未授权访问"},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        logger.warning(f"账号已被禁用: user_id={user_id}, username={user.username}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 1011, "message": "账号已被禁用"}
        )
    
    logger.debug(f"用户认证成功: user_id={user_id}, username={user.username}")
    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    获取当前用户（可选认证）
    
    尝试从请求中获取用户信息，如果未登录则返回 None。
    """
    if not credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None


async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    获取当前管理员用户（需要管理员权限）
    
    管理员判断条件：role >= 2
    """
    if current_user.role < 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 1022, "message": "权限不足"}
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    获取当前超级管理员用户（需要超级管理员权限）
    
    超级管理员判断条件：role == 3
    """
    if current_user.role < 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 1022, "message": "权限不足"}
        )
    return current_user
