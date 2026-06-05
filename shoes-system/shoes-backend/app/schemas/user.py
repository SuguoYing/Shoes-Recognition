"""
用户相关数据模式模块

本模块定义用户相关的 Pydantic 数据模式。
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """用户注册请求模式"""
    username: str = Field(..., min_length=4, max_length=50, description="用户名，4-50字符")
    email: EmailStr = Field(..., description="邮箱地址")
    password: str = Field(..., min_length=8, description="密码，至少8位，必须包含字母和数字")
    nickname: Optional[str] = Field(default=None, max_length=50, description="昵称")


class UserLogin(BaseModel):
    """用户登录请求模式"""
    account: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")


class UserInfo(BaseModel):
    """用户信息响应模式"""
    user_id: str = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: Optional[str] = Field(default=None, description="邮箱地址")
    nickname: Optional[str] = Field(default=None, description="昵称")
    avatar_url: Optional[str] = Field(default=None, description="头像URL")
    role: int = Field(default=1, description="角色：1-普通用户, 2-管理员, 3-超级管理员")
    is_active: bool = Field(default=True, description="账号是否激活")
    created_at: Optional[datetime] = Field(default=None, description="创建时间")
    last_login_at: Optional[datetime] = Field(default=None, description="最后登录时间")

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """用户更新请求模式"""
    nickname: Optional[str] = Field(default=None, max_length=50, description="昵称")
    avatar_url: Optional[str] = Field(default=None, max_length=500, description="头像URL")


class TokenData(BaseModel):
    """Token 响应模式"""
    access_token: str = Field(..., description="JWT 访问令牌")
    refresh_token: str = Field(..., description="JWT 刷新令牌")
    token_type: str = Field(default="Bearer", description="令牌类型")
    expires_in: int = Field(default=7200, description="过期时间（秒）")
    user: UserInfo = Field(..., description="用户信息")


class ChangePassword(BaseModel):
    """修改密码请求模式"""
    old_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=8, description="新密码，至少8位")


class PasswordReset(BaseModel):
    """重置密码请求模式"""
    email: EmailStr = Field(..., description="注册邮箱")
