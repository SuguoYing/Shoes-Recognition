"""
用户补充信息模型模块

本模块定义用户补充信息相关的数据库模型。
"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class UserSupplement(SQLModel, table=True):
    """
    用户补充信息表
    
    存储用户提交的手动输入信息，将作为LLM的输入上下文。
    """
    __tablename__ = "user_supplements"
    
    supplement_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="补充信息唯一标识，UUID格式"
    )
    
    task_id: str = Field(
        max_length=36,
        unique=True,
        index=True,
        description="关联任务ID（逻辑外键→detection_tasks，一对一）"
    )
    
    manual_material: Optional[str] = Field(
        default=None,
        max_length=50,
        description="用户指定的材质（如'真皮'、'帆布'）"
    )
    
    manual_dirt_level: Optional[str] = Field(
        default=None,
        max_length=20,
        description="脏污程度：clean/light/medium/heavy/severe"
    )
    
    manual_dirt_desc: Optional[str] = Field(
        default=None,
        description="脏污具体描述（如'鞋头有泥渍，鞋跟磨损'）"
    )
    
    user_notes: Optional[str] = Field(
        default=None,
        description="用户附加说明（如'限量版，请小心'）"
    )
    
    priority_flag: bool = Field(
        default=False,
        description="是否优先处理"
    )
    
    is_used_in_llm: bool = Field(
        default=False,
        description="是否已用于LLM输入"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="提交时间"
    )


class UserSupplementCreate(SQLModel):
    """创建用户补充信息请求模型"""
    task_id: str
    manual_material: Optional[str] = None
    manual_dirt_level: Optional[str] = None
    manual_dirt_desc: Optional[str] = None
    user_notes: Optional[str] = None
    priority_flag: bool = False


class UserSupplementUpdate(SQLModel):
    """更新用户补充信息请求模型"""
    manual_material: Optional[str] = None
    manual_dirt_level: Optional[str] = None
    manual_dirt_desc: Optional[str] = None
    user_notes: Optional[str] = None
    priority_flag: Optional[bool] = None
    is_used_in_llm: Optional[bool] = None


class UserSupplementResponse(SQLModel):
    """用户补充信息响应模型"""
    supplement_id: str
    task_id: str
    manual_material: Optional[str] = None
    manual_dirt_level: Optional[str] = None
    manual_dirt_desc: Optional[str] = None
    user_notes: Optional[str] = None
    priority_flag: bool
    is_used_in_llm: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
