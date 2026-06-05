"""
用户收藏模型模块

本模块定义用户收藏相关的数据库模型。
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class UserFavorite(SQLModel, table=True):
    """
    用户收藏表
    """
    __tablename__ = "user_favorites"
    
    favorite_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="收藏记录唯一标识，UUID格式"
    )
    
    user_id: str = Field(
        max_length=36,
        index=True,
        description="用户ID（逻辑外键→users）"
    )
    
    instance_id: str = Field(
        max_length=36,
        index=True,
        description="关联鞋实例ID（逻辑外键→shoe_instances）"
    )
    
    favorite_type: str = Field(
        default="favorite",
        max_length=20,
        description="类型：history(历史)/favorite(收藏)"
    )
    
    remark: Optional[str] = Field(
        default=None,
        max_length=255,
        description="用户备注"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )


class UserFavoriteCreate(SQLModel):
    """创建用户收藏请求模型"""
    instance_id: str
    favorite_type: str = "favorite"
    remark: Optional[str] = None


class UserFavoriteUpdate(SQLModel):
    """更新用户收藏请求模型"""
    remark: Optional[str] = None


class UserFavoriteResponse(SQLModel):
    """用户收藏响应模型"""
    favorite_id: str
    user_id: str
    instance_id: str
    favorite_type: str
    remark: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
