"""
图片资源模型模块

本模块定义图片资源相关的数据库模型。
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class Image(SQLModel, table=True):
    """
    图片资源表
    
    统一存储原图、裁剪图、缩略图。
    """
    __tablename__ = "images"
    
    image_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="图片唯一标识，UUID格式"
    )
    
    user_id: str = Field(
        max_length=36,
        index=True,
        description="上传用户ID（逻辑外键→users）"
    )
    
    original_filename: str = Field(
        max_length=255,
        description="原始文件名"
    )
    
    stored_filename: str = Field(
        max_length=255,
        description="存储文件名（UUID）"
    )
    
    file_path: str = Field(
        max_length=500,
        description="相对存储路径"
    )
    
    file_size_kb: Optional[int] = Field(
        default=None,
        description="文件大小（KB）"
    )
    
    width_px: Optional[int] = Field(
        default=None,
        description="宽度（像素）"
    )
    
    height_px: Optional[int] = Field(
        default=None,
        description="高度（像素）"
    )
    
    format: Optional[str] = Field(
        default=None,
        max_length=10,
        description="格式：jpg/png/webp"
    )
    
    image_type: str = Field(
        default="original",
        max_length=20,
        description="类型：original(原图)/crop(裁剪图)/thumb(缩略图)"
    )
    
    parent_image_id: Optional[str] = Field(
        default=None,
        max_length=36,
        description="父图片ID（裁剪图关联原图，逻辑外键）"
    )
    
    is_deleted: bool = Field(
        default=False,
        description="软删除标记"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="上传时间"
    )


class ImageCreate(SQLModel):
    """创建图片请求模型"""
    user_id: str
    original_filename: str
    stored_filename: str
    file_path: str
    file_size_kb: Optional[int] = None
    width_px: Optional[int] = None
    height_px: Optional[int] = None
    format: Optional[str] = None
    image_type: str = "original"
    parent_image_id: Optional[str] = None


class ImageUpdate(SQLModel):
    """更新图片请求模型"""
    is_deleted: Optional[bool] = None


class ImageResponse(SQLModel):
    """图片响应模型"""
    image_id: str
    user_id: str
    original_filename: str
    stored_filename: str
    file_path: str
    file_size_kb: Optional[int] = None
    width_px: Optional[int] = None
    height_px: Optional[int] = None
    format: Optional[str] = None
    image_type: str
    parent_image_id: Optional[str] = None
    is_deleted: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
