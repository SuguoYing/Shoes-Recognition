"""
子模型推理结果模型模块

本模块定义子模型推理结果相关的数据库模型。
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from decimal import Decimal
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
import uuid


class ModelInference(SQLModel, table=True):
    """
    子模型推理结果表
    
    记录每个AI模型的原始输出，用于效果追溯和模型优化。
    """
    __tablename__ = "model_inferences"
    
    inference_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="推理结果唯一标识，UUID格式"
    )
    
    instance_id: str = Field(
        max_length=36,
        index=True,
        description="关联鞋实例ID（逻辑外键→shoe_instances）"
    )
    
    model_type: str = Field(
        max_length=20,
        description="模型类型：yolo/classifier/brand/material/color"
    )
    
    model_version: str = Field(
        max_length=20,
        description="模型版本号"
    )
    
    result_value: Optional[str] = Field(
        default=None,
        max_length=100,
        description="识别结果（如'Nike'、'运动鞋'）"
    )
    
    confidence: Optional[Decimal] = Field(
        default=None,
        max_digits=5,
        decimal_places=4,
        description="置信度（0.0001-1.0000）"
    )
    
    top_k_results: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="Top-K候选结果"
    )
    
    processing_ms: Optional[int] = Field(
        default=None,
        description="该模型推理耗时（毫秒）"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="推理时间"
    )


class ModelInferenceCreate(SQLModel):
    """创建模型推理结果请求模型"""
    instance_id: str
    model_type: str
    model_version: str
    result_value: Optional[str] = None
    confidence: Optional[Decimal] = None
    top_k_results: Optional[List[Dict[str, Any]]] = None
    processing_ms: Optional[int] = None


class ModelInferenceResponse(SQLModel):
    """模型推理结果响应模型"""
    inference_id: str
    instance_id: str
    model_type: str
    model_version: str
    result_value: Optional[str] = None
    confidence: Optional[Decimal] = None
    top_k_results: Optional[List[Dict[str, Any]]] = None
    processing_ms: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
