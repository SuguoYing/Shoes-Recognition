"""
鞋实例模型模块

本模块定义鞋实例相关的数据库模型。
"""

from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
import uuid


class ShoeInstance(SQLModel, table=True):
    """
    鞋实例表
    
    单张图片可能检测到多只鞋，每只鞋一条记录。
    """
    __tablename__ = "shoe_instances"
    
    instance_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="鞋实例唯一标识，UUID格式"
    )
    
    task_id: str = Field(
        max_length=36,
        index=True,
        description="关联任务ID（逻辑外键→detection_tasks）"
    )
    
    sequence_num: int = Field(
        default=1,
        description="同任务中的序号（1,2,3...）"
    )
    
    is_primary: bool = Field(
        default=False,
        description="是否主鞋"
    )
    
    bbox_x: Optional[Decimal] = Field(
        default=None,
        max_digits=6,
        decimal_places=3,
        description="检测框X坐标（归一化0-1）"
    )
    
    bbox_y: Optional[Decimal] = Field(
        default=None,
        max_digits=6,
        decimal_places=3,
        description="检测框Y坐标"
    )
    
    bbox_width: Optional[Decimal] = Field(
        default=None,
        max_digits=6,
        decimal_places=3,
        description="检测框宽度"
    )
    
    bbox_height: Optional[Decimal] = Field(
        default=None,
        max_digits=6,
        decimal_places=3,
        description="检测框高度"
    )
    
    bbox_pixels: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="像素坐标（如{'x':100,'y':200,'w':300,'h':400}）"
    )
    
    cropped_image_id: Optional[str] = Field(
        default=None,
        max_length=36,
        description="裁剪后图片ID（逻辑外键→images）"
    )
    
    yolo_confidence: Optional[Decimal] = Field(
        default=None,
        max_digits=5,
        decimal_places=4,
        description="YOLO检测置信度"
    )
    
    final_shoe_type: Optional[str] = Field(
        default=None,
        max_length=50,
        description="最终鞋型（综合AI+用户纠正）"
    )
    
    final_brand: Optional[str] = Field(
        default=None,
        max_length=50,
        description="最终品牌"
    )
    
    final_material: Optional[str] = Field(
        default=None,
        max_length=50,
        description="最终材质"
    )
    
    final_color: Optional[str] = Field(
        default=None,
        max_length=50,
        description="最终颜色"
    )
    
    final_dirt_level: Optional[str] = Field(
        default=None,
        max_length=20,
        description="最终脏污级别（AI评估或用户指定）"
    )
    
    combined_confidence: Optional[float] = Field(
        default=None,
        description="综合置信度（多模型加权）"
    )
    
    correction_count: int = Field(
        default=0,
        description="被纠正次数"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )


class ShoeInstanceCreate(SQLModel):
    """创建鞋实例请求模型"""
    task_id: str
    sequence_num: int = 1
    is_primary: bool = False
    bbox_x: Optional[Decimal] = None
    bbox_y: Optional[Decimal] = None
    bbox_width: Optional[Decimal] = None
    bbox_height: Optional[Decimal] = None
    bbox_pixels: Optional[Dict[str, Any]] = None
    cropped_image_id: Optional[str] = None
    yolo_confidence: Optional[Decimal] = None


class ShoeInstanceUpdate(SQLModel):
    """更新鞋实例请求模型"""
    final_shoe_type: Optional[str] = None
    final_brand: Optional[str] = None
    final_material: Optional[str] = None
    final_color: Optional[str] = None
    final_dirt_level: Optional[str] = None
    combined_confidence: Optional[float] = None
    correction_count: Optional[int] = None


class ShoeInstanceResponse(SQLModel):
    """鞋实例响应模型"""
    instance_id: str
    task_id: str
    sequence_num: int
    is_primary: bool
    bbox_x: Optional[Decimal] = None
    bbox_y: Optional[Decimal] = None
    bbox_width: Optional[Decimal] = None
    bbox_height: Optional[Decimal] = None
    bbox_pixels: Optional[Dict[str, Any]] = None
    cropped_image_id: Optional[str] = None
    yolo_confidence: Optional[Decimal] = None
    final_shoe_type: Optional[str] = None
    final_brand: Optional[str] = None
    final_material: Optional[str] = None
    final_color: Optional[str] = None
    final_dirt_level: Optional[str] = None
    combined_confidence: Optional[float] = None
    correction_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True
