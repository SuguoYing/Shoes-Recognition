"""
用户纠正模型模块

本模块定义用户纠正相关的数据库模型。
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class UserCorrection(SQLModel, table=True):
    """
    用户纠正表
    
    记录用户对AI识别结果的纠正，用于模型迭代。
    """
    __tablename__ = "user_corrections"
    
    correction_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="纠正记录唯一标识，UUID格式"
    )
    
    instance_id: str = Field(
        max_length=36,
        index=True,
        description="关联鞋实例ID（逻辑外键→shoe_instances）"
    )
    
    user_id: str = Field(
        max_length=36,
        index=True,
        description="纠正用户ID（逻辑外键→users）"
    )
    
    field_name: str = Field(
        max_length=20,
        description="纠正字段：shoe_type/brand/material/color/dirt_level"
    )
    
    original_ai_value: Optional[str] = Field(
        default=None,
        max_length=100,
        description="AI原值"
    )
    
    user_corrected_value: str = Field(
        max_length=100,
        description="用户纠正值"
    )
    
    correction_reason: Optional[str] = Field(
        default=None,
        description="纠正原因（可选）"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="纠正时间"
    )


class UserCorrectionCreate(SQLModel):
    """创建用户纠正请求模型"""
    instance_id: str
    user_id: str
    field_name: str
    original_ai_value: Optional[str] = None
    user_corrected_value: str
    correction_reason: Optional[str] = None


class UserCorrectionResponse(SQLModel):
    """用户纠正响应模型"""
    correction_id: str
    instance_id: str
    user_id: str
    field_name: str
    original_ai_value: Optional[str] = None
    user_corrected_value: str
    correction_reason: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
