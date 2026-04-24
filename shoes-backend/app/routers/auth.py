"""
认证授权路由模块

本模块实现用户认证相关的所有接口：
1. 用户注册
2. 用户登录
3. 用户登出
4. 刷新 Token
5. 获取当前用户信息
6. 修改密码
7. 重置密码
"""

import logging
import re
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserInfo, ChangePassword, PasswordReset, TokenData
from app.schemas.common import ResponseModel
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from app.dependencies import get_current_user
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


class AuthErrorCode:
    """认证相关错误码"""
    USERNAME_EXISTS = (1001, "用户名已存在")
    EMAIL_EXISTS = (1002, "邮箱已注册")
    PASSWORD_TOO_WEAK = (1003, "密码强度不足")
    INVALID_USERNAME = (1004, "用户名格式不正确")
    INVALID_CREDENTIALS = (1010, "用户名或密码错误")
    ACCOUNT_DISABLED = (1011, "账号已被禁用")
    LOGIN_TOO_FREQUENT = (1012, "登录过于频繁，请稍后再试")
    TOKEN_EXPIRED = (1020, "Token已过期")
    TOKEN_INVALID = (1021, "Token无效")
    UNAUTHORIZED = (1022, "未授权访问")
    OLD_PASSWORD_WRONG = (1030, "原密码错误")
    SAME_PASSWORD = (1031, "新密码不能与旧密码相同")


def validate_password(password: str) -> bool:
    """
    验证密码格式
    
    密码要求：
    - 至少 8 个字符
    - 包含字母和数字
    
    Args:
        password: 待验证的密码字符串
        
    Returns:
        bool: 密码格式有效返回 True，否则返回 False
    """
    if len(password) < 8:
        return False
    if not re.search(r'[A-Za-z]', password) or not re.search(r'[0-9]', password):
        return False
    return True


def validate_username(username: str) -> bool:
    """
    验证用户名格式
    
    用户名要求：
    - 4-50个字符
    - 只能包含字母、数字、下划线
    
    Args:
        username: 待验证的用户名字符串
        
    Returns:
        bool: 用户名格式有效返回 True，否则返回 False
    """
    if len(username) < 4 or len(username) > 50:
        return False
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False
    return True


@router.post("/register", response_model=ResponseModel)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    用户注册接口
    
    注册新用户账号，会进行以下验证：
    1. 验证用户名格式（4-50字符，只能包含字母、数字、下划线）
    2. 验证密码强度（至少8位，包含字母和数字）
    3. 检查用户名是否已存在
    4. 检查邮箱是否已注册
    
    Args:
        user_in: 用户注册信息，包含用户名、邮箱、密码、昵称
        db: 数据库会话对象
        
    Returns:
        ResponseModel: 包含新创建用户的基本信息
        
    Raises:
        HTTPException: 
            - 400: 用户名格式不正确、密码强度不足、用户名已存在、邮箱已注册
    """
    if not validate_username(user_in.username):
        code, msg = AuthErrorCode.INVALID_USERNAME
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    if not validate_password(user_in.password):
        code, msg = AuthErrorCode.PASSWORD_TOO_WEAK
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    result = await db.execute(select(User).where(User.username == user_in.username))
    if result.scalar_one_or_none():
        code, msg = AuthErrorCode.USERNAME_EXISTS
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    result = await db.execute(select(User).where(User.email == user_in.email))
    if result.scalar_one_or_none():
        code, msg = AuthErrorCode.EMAIL_EXISTS
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    user = User(
        username=user_in.username,
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
        nickname=user_in.nickname or user_in.username,
        role=1,
        is_active=True
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    logger.info(f"用户注册成功：{user.username} (ID: {user.user_id})")
    
    return ResponseModel(
        code=200,
        message="注册成功",
        data={
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
    )


@router.post("/login", response_model=ResponseModel)
async def login(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    用户登录接口
    
    验证用户名/邮箱和密码，支持使用用户名或邮箱进行登录。
    登录成功返回 JWT 访问令牌和刷新令牌。
    
    Args:
        user_in: 用户登录信息，包含账号（用户名或邮箱）和密码
        db: 数据库会话对象
        
    Returns:
        ResponseModel: 包含 access_token、refresh_token、token_type、expires_in 和用户信息
        
    Raises:
        HTTPException:
            - 401: 用户名或密码错误
            - 403: 账号已被禁用
            
    Note:
        登录成功后会更新用户的 last_login_at 字段
    """
    result = await db.execute(
        select(User).where(
            or_(User.username == user_in.account, User.email == user_in.account)
        )
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(user_in.password, user.password_hash):
        code, msg = AuthErrorCode.INVALID_CREDENTIALS
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": code, "message": msg},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        code, msg = AuthErrorCode.ACCOUNT_DISABLED
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": code, "message": msg}
        )
    
    user.last_login_at = datetime.utcnow()
    await db.commit()
    
    access_token = create_access_token(data={"sub": user.user_id})
    refresh_token = create_refresh_token(data={"sub": user.user_id})
    
    logger.info(f"用户登录成功：{user.username} (ID: {user.user_id})")
    
    # 构建用户信息，将 role 转换为字符串格式
    role_map = {1: "user", 2: "admin", 3: "superadmin"}
    user_data = UserInfo.model_validate(user).model_dump()
    user_data["role"] = role_map.get(user.role, "user")
    
    return ResponseModel(
        code=200,
        message="登录成功",
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user_data
        }
    )


@router.post("/logout", response_model=ResponseModel)
async def logout(current_user: User = Depends(get_current_user)):
    """
    用户登出接口
    
    用户登出操作，记录登出日志。
    
    Args:
        current_user: 当前登录用户对象，通过依赖注入获取
        
    Returns:
        ResponseModel: 登出成功消息
        
    Note:
        当前实现仅记录日志，实际项目中应该将 Token 加入黑名单实现真正的登出
    """
    logger.info(f"用户登出：{current_user.username} (ID: {current_user.user_id})")
    
    return ResponseModel(
        code=200,
        message="登出成功"
    )


@router.post("/refresh", response_model=ResponseModel)
async def refresh_token(
    authorization: str = Header(..., description="Bearer {refresh_token}"),
    db: AsyncSession = Depends(get_db)
):
    """
    刷新访问令牌接口
    
    使用有效的刷新令牌获取新的访问令牌。
    当访问令牌过期时，可以使用此接口获取新的访问令牌而无需重新登录。
    
    Args:
        authorization: HTTP 请求头中的 Authorization，格式为 "Bearer {refresh_token}"
        db: 数据库会话对象
        
    Returns:
        ResponseModel: 包含新的 access_token 和过期时间
        
    Raises:
        HTTPException:
            - 401: Token 格式无效、Token 已过期、Token 类型不正确、用户不存在或账号已禁用
            
    Note:
        刷新令牌本身也有有效期，过期后需要重新登录
    """
    # 从 Authorization header 中提取 token
    if not authorization.startswith("Bearer "):
        code, msg = AuthErrorCode.TOKEN_INVALID
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": code, "message": msg},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    refresh_token = authorization.replace("Bearer ", "")
    payload = decode_token(refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        code, msg = AuthErrorCode.TOKEN_INVALID
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": code, "message": msg},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        code, msg = AuthErrorCode.TOKEN_INVALID
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": code, "message": msg},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        code, msg = AuthErrorCode.TOKEN_INVALID
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": code, "message": msg},
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.user_id})
    
    logger.info(f"Token 刷新成功：{user.username} (ID: {user.user_id})")
    
    return ResponseModel(
        code=200,
        message="刷新成功",
        data={
            "access_token": access_token,
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    )


@router.get("/me", response_model=ResponseModel)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息接口
    
    获取当前登录用户的详细信息，包括用户ID、用户名、邮箱、昵称、头像、角色等。
    
    Args:
        current_user: 当前登录用户对象，通过依赖注入获取
        
    Returns:
        ResponseModel: 包含当前用户的详细信息
        
    Note:
        角色信息会被转换为字符串格式（user/admin/superadmin）
    """
    # 将 role 转换为字符串格式
    role_map = {1: "user", 2: "admin", 3: "superadmin"}
    user_data = UserInfo.model_validate(current_user).model_dump()
    user_data["role"] = role_map.get(current_user.role, "user")
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=user_data
    )


@router.put("/password", response_model=ResponseModel)
async def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    修改密码接口
    
    修改当前登录用户的登录密码，需要验证原密码。
    
    Args:
        password_data: 密码修改信息，包含原密码和新密码
        current_user: 当前登录用户对象，通过依赖注入获取
        db: 数据库会话对象
        
    Returns:
        ResponseModel: 密码修改成功消息
        
    Raises:
        HTTPException:
            - 400: 原密码错误、新密码强度不足、新密码与原密码相同
            
    Note:
        新密码必须符合密码强度要求（至少8位，包含字母和数字）
    """
    if not verify_password(password_data.old_password, current_user.password_hash):
        code, msg = AuthErrorCode.OLD_PASSWORD_WRONG
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    if not validate_password(password_data.new_password):
        code, msg = AuthErrorCode.PASSWORD_TOO_WEAK
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    if password_data.old_password == password_data.new_password:
        code, msg = AuthErrorCode.SAME_PASSWORD
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": msg}
        )
    
    current_user.password_hash = get_password_hash(password_data.new_password)
    await db.commit()
    
    logger.info(f"密码修改成功：{current_user.username} (ID: {current_user.user_id})")
    
    return ResponseModel(
        code=200,
        message="密码修改成功"
    )


@router.post("/password/reset", response_model=ResponseModel)
async def reset_password(
    reset_data: PasswordReset,
    db: AsyncSession = Depends(get_db)
):
    """
    重置密码接口（忘记密码）
    
    请求密码重置，系统会发送密码重置链接到用户邮箱。
    出于安全考虑，无论邮箱是否存在，都返回相同的成功消息。
    
    Args:
        reset_data: 密码重置请求，包含用户注册邮箱
        db: 数据库会话对象
        
    Returns:
        ResponseModel: 重置链接已发送的消息（无论邮箱是否存在都返回相同消息）
        
    Note:
        当前实现仅记录日志，实际项目中需要实现邮件发送功能
        出于安全考虑，不暴露邮箱是否存在的敏感信息
    """
    result = await db.execute(select(User).where(User.email == reset_data.email))
    user = result.scalar_one_or_none()
    
    if not user:
        return ResponseModel(
            code=200,
            message="重置链接已发送至邮箱"
        )
    
    logger.info(f"密码重置请求：{user.username} (ID: {user.user_id}, Email: {user.email})")
    
    return ResponseModel(
        code=200,
        message="重置链接已发送至邮箱"
    )
