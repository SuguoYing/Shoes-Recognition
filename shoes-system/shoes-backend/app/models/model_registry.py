"""
模型注册表模块

本模块定义模型注册相关的数据库模型。
"""

from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
import uuid


class ModelRegistry(SQLModel, table=True):
    """
    模型注册表
    
    记录系统中所有AI模型的版本信息，用于模型管理和版本控制。
    """
    __tablename__ = "model_registry"
    
    model_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="模型唯一标识，UUID格式"
    )
    
    model_type: str = Field(
        max_length=20,
        index=True,
        description="模型类型：yolo/classifier/brand/material/color/llm"
    )
    
    name: str = Field(
        max_length=100,
        description="模型名称"
    )
    
    version: str = Field(
        max_length=20,
        description="版本号"
    )
    
    file_path: Optional[str] = Field(
        default=None,
        max_length=500,
        description="模型文件路径"
    )
    
    description: Optional[str] = Field(
        default=None,
        description="模型描述"
    )
    
    is_default: bool = Field(
        default=False,
        description="是否为默认模型"
    )
    
    is_active: bool = Field(
        default=True,
        description="是否启用"
    )
    
    accuracy: Optional[Decimal] = Field(
        default=None,
        max_digits=5,
        decimal_places=4,
        description="准确率"
    )
    
    total_inferences: int = Field(
        default=0,
        description="总推理次数"
    )
    
    config: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="模型配置参数"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )
    
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="更新时间"
    )


class ModelRegistryCreate(SQLModel):
    """创建模型注册请求模型"""
    model_type: str = Field(max_length=20)
    name: str = Field(max_length=100)
    version: str = Field(max_length=20)
    file_path: Optional[str] = None
    description: Optional[str] = None
    is_default: bool = False
    accuracy: Optional[Decimal] = None
    config: Optional[Dict[str, Any]] = None


class ModelRegistryUpdate(SQLModel):
    """更新模型注册请求模型"""
    name: Optional[str] = None
    description: Optional[str] = None
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None
    accuracy: Optional[Decimal] = None
    config: Optional[Dict[str, Any]] = None


class ModelRegistryResponse(SQLModel):
    """模型注册响应模型"""
    model_id: str
    model_type: str
    name: str
    version: str
    file_path: Optional[str] = None
    description: Optional[str] = None
    is_default: bool
    is_active: bool
    accuracy: Optional[Decimal] = None
    total_inferences: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
