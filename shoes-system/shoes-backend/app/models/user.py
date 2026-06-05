"""
用户模型模块

本模块定义用户相关的数据库模型。
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class User(SQLModel, table=True):
    """
    用户表
    
    存储用户基础信息与认证数据。
    """
    __tablename__ = "users"
    
    user_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="用户唯一标识，UUID格式"
    )
    
    username: str = Field(
        max_length=50,
        unique=True,
        index=True,
        description="用户名，唯一"
    )
    
    email: Optional[str] = Field(
        default=None,
        max_length=100,
        unique=True,
        index=True,
        description="邮箱，唯一"
    )
    
    phone: Optional[str] = Field(
        default=None,
        max_length=20,
        description="手机号"
    )
    
    password_hash: str = Field(
        max_length=255,
        description="bcrypt哈希密码"
    )
    
    nickname: Optional[str] = Field(
        default=None,
        max_length=50,
        description="昵称"
    )
    
    avatar_url: Optional[str] = Field(
        default=None,
        max_length=500,
        description="头像URL"
    )
    
    role: int = Field(
        default=1,
        description="1-普通用户, 2-管理员, 3-超级管理员"
    )
    
    is_active: bool = Field(
        default=True,
        description="账号是否激活"
    )
    
    last_login_at: Optional[datetime] = Field(
        default=None,
        description="最后登录时间"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )
    
    updated_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="更新时间"
    )


class UserCreate(SQLModel):
    """创建用户请求模型"""
    username: str = Field(max_length=50)
    email: str = Field(max_length=100)
    password: str = Field(min_length=8)
    nickname: Optional[str] = Field(default=None, max_length=50)


class UserLogin(SQLModel):
    """用户登录请求模型"""
    account: str = Field(description="用户名或邮箱")
    password: str = Field(description="密码")


class UserUpdate(SQLModel):
    """更新用户请求模型"""
    nickname: Optional[str] = Field(default=None, max_length=50)
    avatar_url: Optional[str] = Field(default=None, max_length=500)


class UserResponse(SQLModel):
    """用户响应模型"""
    user_id: str
    username: str
    email: Optional[str] = None
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    role: int
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Token(SQLModel):
    """Token响应模型"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int


class TokenPayload(SQLModel):
    """Token载荷模型"""
    sub: str
    exp: int
    type: str
