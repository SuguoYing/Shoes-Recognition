"""
大模型建议模型模块

本模块定义大模型建议相关的数据库模型。
采用混合设计：关键字段结构化存储便于统计，完整方案以Markdown格式存储便于前端展示。
"""

from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
import uuid


class LLMSuggestion(SQLModel, table=True):
    """
    大模型建议表
    
    存储LLM生成的洗涤和保养方案。
    """
    __tablename__ = "llm_suggestions"
    
    suggestion_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="建议唯一标识，UUID格式"
    )
    
    instance_id: str = Field(
        max_length=36,
        unique=True,
        index=True,
        description="关联鞋实例ID（逻辑外键→shoe_instances，一对一）"
    )
    
    llm_model: str = Field(
        max_length=50,
        description="LLM模型（如GPT-4/Claude-3/Qwen-72B）"
    )
    
    llm_input_context: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSON),
        description="完整输入上下文（包含AI识别结果+用户补充）"
    )
    
    input_token_count: Optional[int] = Field(
        default=None,
        description="输入Token数"
    )
    
    output_token_count: Optional[int] = Field(
        default=None,
        description="输出Token数"
    )
    
    content_markdown: Optional[str] = Field(
        default=None,
        description="完整洗涤保养方案（Markdown格式，前端直接渲染）"
    )
    
    difficulty_level: Optional[str] = Field(
        default=None,
        max_length=20,
        description="难度：easy/medium/hard/expert"
    )
    
    estimated_time: Optional[int] = Field(
        default=None,
        description="预计耗时（分钟）"
    )
    
    estimated_cost: Optional[Decimal] = Field(
        default=None,
        max_digits=8,
        decimal_places=2,
        description="预计费用（元）"
    )
    
    raw_llm_response: Optional[str] = Field(
        default=None,
        description="LLM原始返回文本（备用）"
    )
    
    regenerated_count: int = Field(
        default=0,
        description="重生成次数"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="生成时间"
    )


class LLMSuggestionCreate(SQLModel):
    """创建大模型建议请求模型"""
    instance_id: str
    llm_model: str
    llm_input_context: Optional[Dict[str, Any]] = None
    input_token_count: Optional[int] = None
    output_token_count: Optional[int] = None
    content_markdown: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_time: Optional[int] = None
    estimated_cost: Optional[Decimal] = None
    raw_llm_response: Optional[str] = None


class LLMSuggestionUpdate(SQLModel):
    """更新大模型建议请求模型"""
    content_markdown: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_time: Optional[int] = None
    estimated_cost: Optional[Decimal] = None
    regenerated_count: Optional[int] = None


class LLMSuggestionResponse(SQLModel):
    """大模型建议响应模型"""
    suggestion_id: str
    instance_id: str
    llm_model: str
    llm_input_context: Optional[Dict[str, Any]] = None
    input_token_count: Optional[int] = None
    output_token_count: Optional[int] = None
    content_markdown: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_time: Optional[int] = None
    estimated_cost: Optional[Decimal] = None
    regenerated_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True
