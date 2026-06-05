"""
检测任务相关 Schema 模块

本模块定义检测任务相关的请求和响应模型。
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from decimal import Decimal


class DetectionTaskCreate(BaseModel):
    """提交检测任务请求模型"""
    manual_material: Optional[str] = Field(default=None, max_length=50, description="用户指定的材质")
    manual_dirt_level: Optional[str] = Field(default=None, description="脏污程度：clean/light/medium/heavy/severe")
    manual_dirt_desc: Optional[str] = Field(default=None, description="脏污具体描述")
    user_notes: Optional[str] = Field(default=None, description="附加说明")
    detect_brand: bool = Field(default=True, description="是否识别品牌")
    priority: bool = Field(default=False, description="是否优先处理")


class DetectionTaskCreateResponse(BaseModel):
    """提交检测任务响应模型（精简版）"""
    task_id: str = Field(description="任务ID，用于后续查询状态和结果")
    status: str = Field(description="任务状态：pending")
    estimated_time_ms: int = Field(description="预计处理耗时（毫秒）")


class TaskStatusResponse(BaseModel):
    """任务状态响应模型"""
    task_id: str = Field(description="任务ID")
    status: str = Field(description="任务状态：pending/processing/completed/failed/cancelled")
    progress: int = Field(ge=0, le=100, description="总体进度百分比（0-100）")
    stage: Optional[str] = Field(default=None, description="当前阶段")
    stage_message: Optional[str] = Field(default=None, description="当前阶段描述文字")


class OriginalImageInfo(BaseModel):
    """原图信息模型"""
    image_id: str
    url: str
    width: int
    height: int


class TaskInfo(BaseModel):
    """任务信息模型"""
    task_id: str
    status: str
    total_processing_ms: Optional[int] = None
    original_image: OriginalImageInfo


class BoundingBox(BaseModel):
    """边界框模型"""
    normalized: Dict[str, float] = Field(description="归一化坐标")
    pixels: Dict[str, int] = Field(description="像素坐标")


class RecognitionResult(BaseModel):
    """识别结果模型"""
    value: str = Field(description="识别值")
    confidence: float = Field(description="置信度")
    model: Optional[str] = Field(default=None, description="模型版本")
    alternatives: Optional[List[Dict[str, Any]]] = Field(default=None, description="备选结果")


class AIRecognition(BaseModel):
    """AI识别结果模型"""
    shoe_type: Optional[RecognitionResult] = None
    brand: Optional[RecognitionResult] = None
    material: Optional[RecognitionResult] = None
    color: Optional[RecognitionResult] = None


class UserSupplements(BaseModel):
    """用户补充信息模型"""
    manual_material: Optional[str] = None
    manual_dirt_level: Optional[str] = None
    manual_dirt_desc: Optional[str] = None
    user_notes: Optional[str] = None


class FinalAttributes(BaseModel):
    """最终属性模型"""
    shoe_type: Optional[str] = None
    brand: Optional[str] = None
    material: Optional[str] = None
    color: Optional[str] = None
    dirt_level: Optional[str] = None
    dirt_summary: Optional[str] = None


class WashingPlan(BaseModel):
    """洗涤方案模型"""
    suggestion_id: str
    difficulty_level: Optional[str] = None
    estimated_time: Optional[int] = None
    estimated_cost: Optional[Decimal] = None
    content_markdown: Optional[str] = Field(default=None, description="完整洗涤保养方案（Markdown格式）")


class LLMMetadata(BaseModel):
    """LLM元数据模型"""
    model: str
    input_tokens: int
    output_tokens: int
    processing_ms: Optional[int] = None


class ShoeInstanceResult(BaseModel):
    """鞋实例结果模型"""
    instance_id: str
    sequence: int
    is_primary: bool
    bbox: BoundingBox
    cropped_image_url: str
    ai_recognition: AIRecognition
    user_supplements: Optional[UserSupplements] = None
    final_attributes: FinalAttributes
    washing_plan: Optional[WashingPlan] = None
    llm_metadata: Optional[LLMMetadata] = None


class DetectionResultResponse(BaseModel):
    """检测结果响应模型"""
    task_info: TaskInfo
    shoes: List[ShoeInstanceResult]


class TopKResult(BaseModel):
    """Top-K结果模型"""
    label: str
    confidence: float


class ParallelInference(BaseModel):
    """并行推理结果模型"""
    model_type: str
    model_version: str
    result: Optional[str] = None
    confidence: Optional[float] = None
    top5: Optional[List[TopKResult]] = None
    processing_ms: Optional[int] = None


class YOLODetection(BaseModel):
    """YOLO检测结果模型"""
    confidence: float
    bbox: List[int]
    model_version: str
    processing_ms: Optional[int] = None


class ModelDetailsResponse(BaseModel):
    """模型推理详情响应模型"""
    instance_id: str
    yolo_detection: Optional[YOLODetection] = None
    parallel_inferences: Optional[List[ParallelInference]] = None


class FeedbackSubmit(BaseModel):
    """反馈提交模型"""
    rating: int = Field(ge=1, le=5, description="评分1-5")
    comment: Optional[str] = Field(default=None, max_length=500, description="评论")
    issue_type: str = Field(default="none", description="问题类型")


class CorrectionSubmit(BaseModel):
    """纠正提交模型"""
    field: str = Field(description="纠正字段：shoe_type/brand/material/color/dirt_level")
    original_value: str = Field(description="AI原值")
    corrected_value: str = Field(description="用户纠正值")
    reason: Optional[str] = Field(default=None, description="纠正原因")


class CorrectionResponse(BaseModel):
    """纠正响应模型"""
    correction_id: str
    status: str = "recorded"
