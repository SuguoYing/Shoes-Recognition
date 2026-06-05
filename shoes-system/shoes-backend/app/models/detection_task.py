"""
检测任务模型模块

本模块定义检测任务相关的数据库模型。
"""

from datetime import datetime
from typing import Optional, Dict, Any
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
import uuid


class DetectionTask(SQLModel, table=True):
    """
    检测任务主表
    
    记录从上传到大模型完成的完整流程。
    """
    __tablename__ = "detection_tasks"
    
    task_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="任务唯一标识，UUID格式"
    )
    
    user_id: str = Field(
        max_length=36,
        index=True,
        description="用户ID（逻辑外键→users）"
    )
    
    original_image_id: str = Field(
        max_length=36,
        index=True,
        description="原图ID（逻辑外键→images）"
    )
    
    task_status: str = Field(
        default="pending",
        max_length=20,
        description="状态：pending/processing/completed/failed/cancelled"
    )
    
    current_stage: Optional[str] = Field(
        default=None,
        max_length=50,
        description="当前阶段描述（用于前端展示）"
    )
    
    stage_progress: int = Field(
        default=0,
        ge=0,
        le=100,
        description="阶段进度0-100"
    )
    
    yolo_model_version: Optional[str] = Field(
        default=None,
        max_length=20,
        description="YOLO模型版本"
    )
    
    total_shoes_detected: int = Field(
        default=0,
        description="检测到的鞋子数量（0表示未检测到）"
    )
    
    total_processing_ms: Optional[int] = Field(
        default=None,
        description="总耗时（毫秒）"
    )
    
    error_code: Optional[str] = Field(
        default=None,
        max_length=50,
        description="错误码（失败时）"
    )
    
    error_message: Optional[str] = Field(
        default=None,
        description="错误详情"
    )
    
    client_info: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="客户端信息（IP、设备、UA）"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="创建时间"
    )
    
    started_at: Optional[datetime] = Field(
        default=None,
        description="开始处理时间"
    )
    
    completed_at: Optional[datetime] = Field(
        default=None,
        description="完成时间"
    )
    
    is_public: bool = Field(
        default=False,
        description="是否公开到社区"
    )


class DetectionTaskCreate(SQLModel):
    """创建检测任务请求模型"""
    user_id: str
    original_image_id: str
    yolo_model_version: Optional[str] = None
    client_info: Optional[Dict[str, Any]] = None


class DetectionTaskUpdate(SQLModel):
    """更新检测任务请求模型"""
    task_status: Optional[str] = None
    current_stage: Optional[str] = None
    stage_progress: Optional[int] = None
    total_shoes_detected: Optional[int] = None
    total_processing_ms: Optional[int] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    is_public: Optional[bool] = None


class DetectionTaskResponse(SQLModel):
    """检测任务响应模型"""
    task_id: str
    user_id: str
    original_image_id: str
    task_status: str
    current_stage: Optional[str] = None
    stage_progress: int
    yolo_model_version: Optional[str] = None
    total_shoes_detected: int
    total_processing_ms: Optional[int] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    client_info: Optional[Dict[str, Any]] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    is_public: bool = False
    
    class Config:
        from_attributes = True
