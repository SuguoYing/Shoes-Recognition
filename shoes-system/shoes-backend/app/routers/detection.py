"""
检测任务模块路由

本模块实现检测任务相关的所有接口：
1. 提交检测任务（一步式上传图片）
2. 查询任务状态
3. 获取完整检测结果
4. 获取模型推理详情
5. 取消检测任务
6. 提交识别反馈
7. 纠正识别结果
"""

import os
import uuid
import logging
import time
import asyncio
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks, Query, Form, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload

from app.database import get_db, AsyncSessionLocal
from app.services.sse_manager import get_sse_manager, ProgressEvent
from app.models.user import User
from app.models.image import Image
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.models.model_inference import ModelInference
from app.models.llm_suggestion import LLMSuggestion
from app.models.user_supplement import UserSupplement
from app.models.user_correction import UserCorrection
from app.schemas.common import ResponseModel
from app.schemas.recognition import (
    DetectionTaskCreateResponse,
    TaskStatusResponse,
    DetectionResultResponse,
    ModelDetailsResponse,
    FeedbackSubmit,
    CorrectionSubmit,
    CorrectionResponse,
    TaskInfo,
    OriginalImageInfo,
    ShoeInstanceResult,
    WashingPlan,
    AIRecognition,
    FinalAttributes,
    BoundingBox,
    RecognitionResult,
    UserSupplements,
    LLMMetadata,
    ParallelInference,
    YOLODetection,
    TopKResult,
)
from app.dependencies import get_current_user
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


STAGE_MESSAGES = {
    "upload": "图片上传完成",
    "yolo_detection": "正在检测鞋子...",
    "parallel_inference": "正在分析鞋子属性...",
    "llm_generation": "正在生成洗涤建议...",
}

PROGRESS_MAPPING = {
    "upload": 10,
    "yolo_detection": 30,
    "parallel_inference": 60,
    "llm_generation": 90,
}


async def _push_progress(task_id: str, stage: str, progress: int, message: str, status: str = "processing"):
    sse_manager = get_sse_manager()
    event = ProgressEvent(
        event_type="progress",
        task_id=task_id,
        stage=stage,
        progress=progress,
        message=message,
        status=status
    )
    await sse_manager.push_event(event)


async def _push_complete(task_id: str, progress: int = 100):
    sse_manager = get_sse_manager()
    event = ProgressEvent(
        event_type="complete",
        task_id=task_id,
        stage="completed",
        progress=progress,
        message="处理完成",
        status="completed"
    )
    await sse_manager.push_event(event)


async def _push_error(task_id: str, error_message: str, error_code: str = "PROCESSING_ERROR"):
    sse_manager = get_sse_manager()
    event = ProgressEvent(
        event_type="error",
        task_id=task_id,
        message=error_message,
        status="failed",
        data={"error_code": error_code}
    )
    await sse_manager.push_event(event)


async def process_detection_task(task_id: str):
    from app.services.shoe_analysis_service import get_shoe_analysis_service
    
    start_time = time.time()
    
    async with AsyncSessionLocal() as db:
        task = None
        try:
            result = await db.execute(
                select(DetectionTask).where(DetectionTask.task_id == task_id)
            )
            task = result.scalar_one_or_none()
            
            if not task:
                logger.warning(f"检测任务 {task_id} 不存在")
                return
            
            task.task_status = "processing"
            task.current_stage = "yolo_detection"
            task.stage_progress = 10
            await db.commit()
            await _push_progress(task_id, "yolo_detection", 10, "正在检测鞋子...")
            
            image_result = await db.execute(
                select(Image).where(Image.image_id == task.original_image_id)
            )
            image = image_result.scalar_one_or_none()
            
            if not image:
                task.task_status = "failed"
                task.error_code = "IMAGE_NOT_FOUND"
                task.error_message = "图片不存在"
                task.completed_at = datetime.utcnow()
                await db.commit()
                await _push_error(task_id, "图片不存在", "IMAGE_NOT_FOUND")
                return
            
            analysis_service = get_shoe_analysis_service()
            
            task.stage_progress = 20
            await db.commit()
            await _push_progress(task_id, "yolo_detection", 20, "正在检测鞋子...")
            
            logger.info(f"开始分析图片：{image.file_path}")
            analysis_results = await analysis_service.analyze_image(
                image.file_path,
                confidence_threshold=0.5
            )
            
            if not analysis_results:
                logger.warning(f"未检测到鞋子：{task_id}")
                task.task_status = "completed"
                task.current_stage = "completed"
                task.stage_progress = 100
                task.total_shoes_detected = 0
                task.total_processing_ms = int((time.time() - start_time) * 1000)
                task.completed_at = datetime.utcnow()
                await db.commit()
                await _push_complete(task_id)
                return
            
            task.current_stage = "parallel_inference"
            task.stage_progress = 40
            task.total_shoes_detected = len(analysis_results)
            await db.commit()
            await _push_progress(task_id, "parallel_inference", 40, "正在分析鞋子属性...")
            
            supplement_result = await db.execute(
                select(UserSupplement).where(UserSupplement.task_id == task_id)
            )
            user_supplement = supplement_result.scalar_one_or_none()
            
            for idx, analysis in enumerate(analysis_results):
                instance_id = str(uuid.uuid4())
                
                bbox = analysis.detection.bbox
                h = image.height_px if image and image.height_px else 1080
                w = image.width_px if image and image.width_px else 1920
                shoe_instance = ShoeInstance(
                    instance_id=instance_id,
                    task_id=task_id,
                    sequence_num=idx + 1,
                    is_primary=(idx == 0),
                    bbox_x=Decimal(str(bbox.get('x1', 0) / w)) if w > 0 else None,
                    bbox_y=Decimal(str(bbox.get('y1', 0) / h)) if h > 0 else None,
                    bbox_width=Decimal(str(bbox.get('width', 0) / w)) if w > 0 else None,
                    bbox_height=Decimal(str(bbox.get('height', 0) / h)) if h > 0 else None,
                    bbox_pixels={
                        'x': bbox.get('x1', 0),
                        'y': bbox.get('y1', 0),
                        'w': bbox.get('width', 0),
                        'h': bbox.get('height', 0)
                    },
                    yolo_confidence=Decimal(str(analysis.detection.confidence)),
                    final_shoe_type=analysis.category.category,
                    final_brand=analysis.brand.brand,
                    final_material=analysis.material.material,
                    final_color=analysis.colors.primary_color,
                    final_dirt_level=analysis.dirt.dirt_level,
                    combined_confidence=analysis.category.confidence,
                )
                db.add(shoe_instance)
                
                if analysis.detection.confidence > 0:
                    yolo_inference = ModelInference(
                        instance_id=instance_id,
                        model_type="yolo",
                        model_version="yolov11n-shoe-v2",
                        result_value="shoe",
                        confidence=Decimal(str(analysis.detection.confidence)),
                        processing_ms=450,
                    )
                    db.add(yolo_inference)
                
                if analysis.brand.confidence > 0:
                    brand_inference = ModelInference(
                        instance_id=instance_id,
                        model_type="brand",
                        model_version="brand-net-v1.5",
                        result_value=analysis.brand.brand,
                        confidence=Decimal(str(analysis.brand.confidence)),
                        top_k_results=[{"label": k, "confidence": v} for k, v in analysis.brand.all_brands.items()],
                        processing_ms=280,
                    )
                    db.add(brand_inference)
                
                if analysis.category.confidence > 0:
                    category_inference = ModelInference(
                        instance_id=instance_id,
                        model_type="classifier",
                        model_version="efficientnet-b3-v2.1",
                        result_value=analysis.category.category,
                        confidence=Decimal(str(analysis.category.confidence)),
                        top_k_results=[{"label": k, "confidence": v} for k, v in analysis.category.all_categories.items()],
                        processing_ms=320,
                    )
                    db.add(category_inference)
            
            await db.commit()
            
            task.current_stage = "llm_generation"
            task.stage_progress = 70
            await db.commit()
            await _push_progress(task_id, "llm_generation", 70, "正在生成洗涤建议（约需1-2分钟）...")
            
            primary_analysis = analysis_results[0]
            
            logger.info(f"开始调用LLM生成洗涤建议，任务ID: {task_id}")
            recommendations = await analysis_service.generate_recommendations(primary_analysis)
            
            llm_features = recommendations.get('llm_features')
            if llm_features:
                logger.info(f"LLM重新识别特征: {llm_features}")
            
            washing_content = recommendations.get('washing', '暂无洗涤建议')
            care_content = recommendations.get('care', '暂无保养建议')
            
            if care_content.startswith('### 保养建议'):
                care_content = care_content.replace('### 保养建议', '').strip()
            
            content_markdown = f"""## 洗涤方案

### 基本信息
- **鞋型**: {primary_analysis.category.category}
- **品牌**: {primary_analysis.brand.brand}
- **材质**: {primary_analysis.material.material}
- **主要颜色**: {primary_analysis.colors.primary_color}
- **脏污程度**: {primary_analysis.dirt.dirt_level}

{washing_content}

### 保养建议
{care_content}
"""
            
            primary_instance_result = await db.execute(
                select(ShoeInstance).where(
                    ShoeInstance.task_id == task_id,
                    ShoeInstance.is_primary == True
                )
            )
            primary_instance = primary_instance_result.scalar_one_or_none()
            
            if primary_instance:
                primary_instance.final_shoe_type = primary_analysis.category.category
                primary_instance.final_brand = primary_analysis.brand.brand
                primary_instance.final_material = primary_analysis.material.material
                primary_instance.final_color = primary_analysis.colors.primary_color
                logger.info(f"已更新ShoeInstance特征: type={primary_instance.final_shoe_type}, brand={primary_instance.final_brand}")
                
                from app.config import settings
                llm_model = getattr(settings, 'OPENAI_MODEL', 'doubao-seed-2-0-lite-260215')
                
                input_tokens = len(content_markdown) // 4
                output_tokens = len(washing_content + care_content) // 4
                
                llm_suggestion = LLMSuggestion(
                    suggestion_id=str(uuid.uuid4()),
                    instance_id=primary_instance.instance_id,
                    llm_model=llm_model,
                    llm_input_context={
                        "shoe_type": primary_analysis.category.category,
                        "brand": primary_analysis.brand.brand,
                        "material": primary_analysis.material.material,
                        "color": primary_analysis.colors.primary_color,
                        "dirt_level": primary_analysis.dirt.dirt_level,
                        "has_image": primary_analysis.detection.cropped_image is not None,
                        "user_supplement": {
                            "manual_material": user_supplement.manual_material if user_supplement else None,
                            "manual_dirt_level": user_supplement.manual_dirt_level if user_supplement else None,
                            "manual_dirt_desc": user_supplement.manual_dirt_desc if user_supplement else None,
                            "user_notes": user_supplement.user_notes if user_supplement else None,
                        } if user_supplement else None,
                        "llm_features": llm_features
                    },
                    input_token_count=input_tokens,
                    output_token_count=output_tokens,
                    content_markdown=content_markdown,
                    difficulty_level="medium" if primary_analysis.dirt.dirt_level in ["moderate", "medium"] else "easy",
                    estimated_time=30,
                    estimated_cost=Decimal("45.00"),
                )
                db.add(llm_suggestion)
                logger.info(f"LLM建议已保存，使用模型: {llm_model}")
            
            processing_time = int((time.time() - start_time) * 1000)
            task.task_status = "completed"
            task.current_stage = "completed"
            task.stage_progress = 100
            task.total_processing_ms = processing_time
            task.completed_at = datetime.utcnow()
            
            await db.commit()
            await _push_complete(task_id)
            
            logger.info(f"检测任务完成：{task_id}, 耗时：{processing_time}ms")
            
        except Exception as e:
            logger.error(f"处理检测任务失败：{task_id}, 错误：{str(e)}", exc_info=True)
            if task:
                task.task_status = "failed"
                task.error_code = "PROCESSING_ERROR"
                task.error_message = str(e)
                task.completed_at = datetime.utcnow()
                await db.commit()
            await _push_error(task_id, str(e), "PROCESSING_ERROR")


@router.post("/tasks", response_model=ResponseModel[DetectionTaskCreateResponse])
async def create_detection_task(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    image: UploadFile = File(..., description="图片文件"),
    manual_material: Optional[str] = Form(default=None, description="用户指定的材质"),
    manual_dirt_level: Optional[str] = Form(default=None, description="脏污程度"),
    manual_dirt_desc: Optional[str] = Form(default=None, description="脏污具体描述"),
    user_notes: Optional[str] = Form(default=None, description="附加说明"),
    detect_brand: bool = Form(default=True, description="是否识别品牌"),
    priority: bool = Form(default=False, description="是否优先处理"),
):
    """
    提交检测任务（一步式）
    
    上传图片并创建检测任务，后台异步处理。
    """
    if not image.content_type or image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3002, "message": "不支持的图片格式，仅支持 jpg/png/webp"}
        )
    
    try:
        content = await image.read()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3003, "message": "图片损坏无法读取"}
        )
    
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3001, "message": "图片大小超过10MB限制"}
        )
    
    file_extension = image.filename.split(".")[-1] if "." in image.filename else "jpg"
    image_id = str(uuid.uuid4())
    stored_filename = f"{image_id}.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, "images", stored_filename)
    
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 5000, "message": "图片保存失败"}
        )
    
    width, height = 0, 0
    try:
        from PIL import Image as PILImage
        with PILImage.open(file_path) as img:
            width, height = img.size
    except Exception:
        pass
    
    image_record = Image(
        image_id=image_id,
        user_id=current_user.user_id,
        original_filename=image.filename,
        stored_filename=stored_filename,
        file_path=file_path,
        file_size_kb=len(content) // 1024,
        width_px=width,
        height_px=height,
        format=file_extension,
        image_type="original",
    )
    db.add(image_record)
    await db.flush()
    
    task_id = str(uuid.uuid4())
    task = DetectionTask(
        task_id=task_id,
        user_id=current_user.user_id,
        original_image_id=image_id,
        task_status="pending",
        current_stage="upload",
        stage_progress=10,
        yolo_model_version="yolov11n-shoe-v2",
    )
    db.add(task)
    
    if manual_material or manual_dirt_level or manual_dirt_desc or user_notes:
        supplement = UserSupplement(
            supplement_id=str(uuid.uuid4()),
            task_id=task_id,
            manual_material=manual_material,
            manual_dirt_level=manual_dirt_level,
            manual_dirt_desc=manual_dirt_desc,
            user_notes=user_notes,
            priority_flag=priority,
        )
        db.add(supplement)
    
    await db.commit()
    
    background_tasks.add_task(process_detection_task, task_id)
    
    return ResponseModel(
        code=200,
        message="任务创建成功",
        data=DetectionTaskCreateResponse(
            task_id=task_id,
            status="pending",
            estimated_time_ms=8000,
        )
    )


@router.get("/tasks/{task_id}/status", response_model=ResponseModel[TaskStatusResponse])
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    查询任务状态
    
    返回任务当前处理进度和阶段信息。
    """
    logger.info(f"查询任务状态: {task_id}")
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    if task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问该任务"}
        )
    
    stage_message = STAGE_MESSAGES.get(task.current_stage, "")
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=TaskStatusResponse(
            task_id=task.task_id,
            status=task.task_status,
            progress=task.stage_progress,
            stage=task.current_stage,
            stage_message=stage_message,
        )
    )


@router.get("/tasks/{task_id}/stream")
async def stream_task_progress(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    SSE 流式获取任务进度
    
    通过 Server-Sent Events 实时推送任务处理进度。
    前端使用 EventSource API 连接此端点。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    if task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问该任务"}
        )
    
    sse_manager = get_sse_manager()
    
    async def event_stream():
        async for message in sse_manager.event_generator(task_id, timeout=600):
            yield message
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@router.get("/tasks/{task_id}/results", response_model=ResponseModel[DetectionResultResponse])
async def get_detection_results(
    task_id: str,
    include_raw: bool = Query(default=False, description="是否包含模型原始输出"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取完整检测结果
    
    返回任务的完整检测结果，包括所有鞋实例的识别结果和洗涤建议。
    """
    task_result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = task_result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    if task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问该任务"}
        )
    
    if task.task_status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3012, "message": "任务未完成，无法获取结果"}
        )
    
    if task.total_shoes_detected == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3020, "message": "未检测到鞋子"}
        )
    
    image_result = await db.execute(
        select(Image).where(Image.image_id == task.original_image_id)
    )
    image = image_result.scalar_one_or_none()
    
    instances_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.task_id == task_id).order_by(ShoeInstance.sequence_num)
    )
    instances = instances_result.scalars().all()
    
    shoes = []
    for instance in instances:
        inferences_result = await db.execute(
            select(ModelInference).where(ModelInference.instance_id == instance.instance_id)
        )
        inferences = inferences_result.scalars().all()
        
        suggestion_result = await db.execute(
            select(LLMSuggestion).where(LLMSuggestion.instance_id == instance.instance_id)
        )
        suggestion = suggestion_result.scalar_one_or_none()
        
        supplement_result = await db.execute(
            select(UserSupplement).where(UserSupplement.task_id == task_id)
        )
        supplement = supplement_result.scalar_one_or_none()
        
        ai_recognition = AIRecognition()
        for inf in inferences:
            if inf.model_type == "classifier":
                ai_recognition.shoe_type = RecognitionResult(
                    value=inf.result_value or "",
                    confidence=float(inf.confidence) if inf.confidence else 0.0,
                    model=inf.model_version,
                )
            elif inf.model_type == "brand":
                ai_recognition.brand = RecognitionResult(
                    value=inf.result_value or "",
                    confidence=float(inf.confidence) if inf.confidence else 0.0,
                    model=inf.model_version,
                )
        
        user_supplements = None
        if supplement:
            user_supplements = UserSupplements(
                manual_material=supplement.manual_material,
                manual_dirt_level=supplement.manual_dirt_level,
                manual_dirt_desc=supplement.manual_dirt_desc,
                user_notes=supplement.user_notes,
            )
        
        washing_plan = None
        llm_metadata = None
        if suggestion:
            washing_plan = WashingPlan(
                suggestion_id=suggestion.suggestion_id,
                difficulty_level=suggestion.difficulty_level,
                estimated_time=suggestion.estimated_time,
                estimated_cost=suggestion.estimated_cost,
                content_markdown=suggestion.content_markdown,
            )
            llm_metadata = LLMMetadata(
                model=suggestion.llm_model,
                input_tokens=suggestion.input_token_count or 0,
                output_tokens=suggestion.output_token_count or 0,
            )
        
        shoe_result = ShoeInstanceResult(
            instance_id=instance.instance_id,
            sequence=instance.sequence_num,
            is_primary=instance.is_primary,
            bbox=BoundingBox(
                normalized={
                    "x": float(instance.bbox_x) if instance.bbox_x else 0.0,
                    "y": float(instance.bbox_y) if instance.bbox_y else 0.0,
                    "width": float(instance.bbox_width) if instance.bbox_width else 0.0,
                    "height": float(instance.bbox_height) if instance.bbox_height else 0.0,
                },
                pixels=instance.bbox_pixels or {"x": 0, "y": 0, "width": 0, "height": 0},
            ),
            cropped_image_url=f"/api/images/crop/{instance.instance_id}",
            ai_recognition=ai_recognition,
            user_supplements=user_supplements,
            final_attributes=FinalAttributes(
                shoe_type=instance.final_shoe_type,
                brand=instance.final_brand,
                material=instance.final_material,
                color=instance.final_color,
                dirt_level=instance.final_dirt_level,
            ),
            washing_plan=washing_plan,
            llm_metadata=llm_metadata,
        )
        shoes.append(shoe_result)
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=DetectionResultResponse(
            task_info=TaskInfo(
                task_id=task.task_id,
                status=task.task_status,
                total_processing_ms=task.total_processing_ms,
                original_image=OriginalImageInfo(
                    image_id=image.image_id if image else "",
                    url=f"/api/images/{image.image_id}" if image else "",
                    width=image.width_px if image else 0,
                    height=image.height_px if image else 0,
                ),
            ),
            shoes=shoes,
        )
    )


@router.get("/instances/{instance_id}/model-details", response_model=ResponseModel[ModelDetailsResponse])
async def get_model_details(
    instance_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取模型推理详情
    
    返回指定鞋实例的所有模型推理结果，用于效果追溯和模型优化。
    """
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == instance_id)
    )
    instance = instance_result.scalar_one_or_none()
    
    if not instance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3050, "message": "鞋实例不存在"}
        )
    
    task_result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == instance.task_id)
    )
    task = task_result.scalar_one_or_none()
    
    if task and task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问"}
        )
    
    inferences_result = await db.execute(
        select(ModelInference).where(ModelInference.instance_id == instance_id)
    )
    inferences = inferences_result.scalars().all()
    
    yolo_detection = None
    parallel_inferences = []
    
    for inf in inferences:
        if inf.model_type == "yolo":
            bbox_pixels = instance.bbox_pixels or {}
            yolo_detection = YOLODetection(
                confidence=float(inf.confidence) if inf.confidence else 0.0,
                bbox=[
                    bbox_pixels.get('x', 0),
                    bbox_pixels.get('y', 0),
                    bbox_pixels.get('x', 0) + bbox_pixels.get('w', 0),
                    bbox_pixels.get('y', 0) + bbox_pixels.get('h', 0),
                ],
                model_version=inf.model_version,
                processing_ms=inf.processing_ms,
            )
        else:
            top5 = None
            if inf.top_k_results:
                top5 = [TopKResult(label=r.get("label", ""), confidence=r.get("confidence", 0)) for r in inf.top_k_results[:5]]
            
            parallel_inferences.append(ParallelInference(
                model_type=inf.model_type,
                model_version=inf.model_version,
                result=inf.result_value,
                confidence=float(inf.confidence) if inf.confidence else None,
                top5=top5,
                processing_ms=inf.processing_ms,
            ))
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data=ModelDetailsResponse(
            instance_id=instance_id,
            yolo_detection=yolo_detection,
            parallel_inferences=parallel_inferences if parallel_inferences else None,
        )
    )


@router.delete("/tasks/{task_id}", response_model=ResponseModel)
async def cancel_detection_task(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    取消检测任务
    
    取消正在进行的检测任务。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    if task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问该任务"}
        )
    
    if task.task_status in ["completed", "failed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3030, "message": "任务已完成，无法取消"}
        )
    
    if task.task_status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 3031, "message": "任务已取消"}
        )
    
    task.task_status = "cancelled"
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 取消检测任务：{task_id}")
    
    return ResponseModel(
        code=200,
        message="任务已取消"
    )


@router.post("/tasks/{task_id}/feedback", response_model=ResponseModel)
async def submit_feedback(
    task_id: str,
    feedback: FeedbackSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    提交识别反馈
    
    用户对识别结果提交反馈，包括评分和评论。
    """
    result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3010, "message": "任务不存在"}
        )
    
    if task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问该任务"}
        )
    
    logger.info(f"用户 {current_user.user_id} 提交反馈：{task_id}, 评分：{feedback.rating}")
    
    return ResponseModel(
        code=200,
        message="反馈提交成功"
    )


@router.post("/instances/{instance_id}/corrections", response_model=ResponseModel[CorrectionResponse])
async def submit_correction(
    instance_id: str,
    correction: CorrectionSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    纠正识别结果
    
    用户纠正AI识别结果，用于模型迭代优化。
    """
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == instance_id)
    )
    instance = instance_result.scalar_one_or_none()
    
    if not instance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 3050, "message": "鞋实例不存在"}
        )
    
    task_result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == instance.task_id)
    )
    task = task_result.scalar_one_or_none()
    
    if task and task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 3011, "message": "无权访问"}
        )
    
    correction_record = UserCorrection(
        correction_id=str(uuid.uuid4()),
        instance_id=instance_id,
        user_id=current_user.user_id,
        field_name=correction.field,
        original_ai_value=correction.original_value,
        user_corrected_value=correction.corrected_value,
        correction_reason=correction.reason,
    )
    db.add(correction_record)
    
    instance.correction_count += 1
    
    if correction.field == "shoe_type":
        instance.final_shoe_type = correction.corrected_value
    elif correction.field == "brand":
        instance.final_brand = correction.corrected_value
    elif correction.field == "material":
        instance.final_material = correction.corrected_value
    elif correction.field == "color":
        instance.final_color = correction.corrected_value
    elif correction.field == "dirt_level":
        instance.final_dirt_level = correction.corrected_value
    
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 纠正识别结果：{instance_id}, 字段：{correction.field}")
    
    return ResponseModel(
        code=200,
        message="纠正已提交，感谢您的反馈",
        data=CorrectionResponse(
            correction_id=correction_record.correction_id,
            status="recorded",
        )
    )
