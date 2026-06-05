"""
图片资源模块路由

本模块实现图片资源相关的所有接口：
1. 获取原图
2. 获取裁剪图
3. 删除图片
4. 获取头像
"""

import os
import logging
from io import BytesIO
from typing import Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.image import Image
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.schemas.common import ResponseModel
from app.dependencies import get_current_user, get_current_user_optional
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


class ImageErrorCode:
    """图片相关错误码"""
    IMAGE_NOT_FOUND = (5001, "图片不存在")
    NO_PERMISSION = (5002, "无权访问该图片")
    INSTANCE_NOT_FOUND = (5003, "鞋实例不存在")
    ORIGINAL_IMAGE_NOT_FOUND = (5004, "原图不存在")
    AVATAR_NOT_FOUND = (5005, "头像不存在")


SIZE_MAPPING = {
    "original": None,
    "large": (800, 800),
    "medium": (400, 400),
    "small": (200, 200),
}


def _check_image_permission(image: Image, user: User) -> bool:
    """检查用户是否有权限访问图片"""
    if user.role in [2, 3]:
        return True
    return image.user_id == user.user_id


def _crop_image(image_path: str, bbox: dict, max_size: Optional[tuple] = None) -> BytesIO:
    """裁剪图片"""
    from PIL import Image as PILImage
    
    with PILImage.open(image_path) as img:
        x = int(bbox.get('x', 0))
        y = int(bbox.get('y', 0))
        w = int(bbox.get('w', 0))
        h = int(bbox.get('h', 0))
        
        if w > 0 and h > 0:
            cropped = img.crop((x, y, x + w, y + h))
        else:
            cropped = img
        
        if max_size:
            cropped.thumbnail(max_size, PILImage.Resampling.LANCZOS)
        
        buffer = BytesIO()
        img_format = img.format or "JPEG"
        if img_format == "JPEG":
            cropped.save(buffer, format="JPEG", quality=85)
        else:
            cropped.save(buffer, format=img_format)
        buffer.seek(0)
        return buffer


@router.get("/{image_id}")
async def get_image(
    image_id: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取原图

    返回指定ID的原始图片文件。支持公开访问（无需认证），
    但如果用户已登录，会检查是否有权限访问该图片。
    """
    result = await db.execute(
        select(Image).where(Image.image_id == image_id, Image.is_deleted == False)
    )
    image = result.scalar_one_or_none()

    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5001, "message": "图片不存在"}
        )

    # 如果用户已登录，进行权限检查
    if current_user and not _check_image_permission(image, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 5002, "message": "无权访问该图片"}
        )
    
    if not os.path.exists(image.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5001, "message": "图片文件不存在"}
        )
    
    media_type = "image/jpeg"
    if image.format:
        format_lower = image.format.lower()
        if format_lower == "png":
            media_type = "image/png"
        elif format_lower == "webp":
            media_type = "image/webp"
    
    return FileResponse(
        path=image.file_path,
        media_type=media_type,
        filename=image.original_filename
    )


@router.get("/crop/{instance_id}")
async def get_cropped_image(
    instance_id: str,
    size: str = Query("medium", description="图片尺寸：original/large/medium/small"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取裁剪图

    根据鞋实例的边界框裁剪原图，返回指定尺寸的裁剪图。
    支持公开访问（无需认证），但如果用户已登录，会检查权限。
    """
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == instance_id)
    )
    instance = instance_result.scalar_one_or_none()

    if not instance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5003, "message": "鞋实例不存在"}
        )

    task_result = await db.execute(
        select(DetectionTask).where(DetectionTask.task_id == instance.task_id)
    )
    task = task_result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5003, "message": "关联任务不存在"}
        )

    # 如果用户已登录，进行权限检查
    if current_user and task.user_id != current_user.user_id and current_user.role not in [2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 5002, "message": "无权访问该图片"}
        )
    
    image_result = await db.execute(
        select(Image).where(
            Image.image_id == task.original_image_id,
            Image.is_deleted == False
        )
    )
    image = image_result.scalar_one_or_none()
    
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5004, "message": "原图不存在"}
        )
    
    if not os.path.exists(image.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5001, "message": "图片文件不存在"}
        )
    
    max_size = SIZE_MAPPING.get(size, SIZE_MAPPING["medium"])
    
    bbox = instance.bbox_pixels or {}
    
    try:
        buffer = _crop_image(image.file_path, bbox, max_size)
    except Exception as e:
        logger.error(f"裁剪图片失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 5000, "message": "图片处理失败"}
        )
    
    media_type = "image/jpeg"
    if image.format:
        format_lower = image.format.lower()
        if format_lower == "png":
            media_type = "image/png"
        elif format_lower == "webp":
            media_type = "image/webp"
    
    return StreamingResponse(
        content=buffer,
        media_type=media_type,
        headers={
            "Content-Disposition": f"inline; filename=crop_{instance_id}.jpg"
        }
    )


@router.delete("/{image_id}", response_model=ResponseModel)
async def delete_image(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除图片
    
    软删除指定的图片（标记为已删除）。
    """
    result = await db.execute(
        select(Image).where(Image.image_id == image_id, Image.is_deleted == False)
    )
    image = result.scalar_one_or_none()
    
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5001, "message": "图片不存在"}
        )
    
    if not _check_image_permission(image, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": 5002, "message": "无权删除该图片"}
        )
    
    image.is_deleted = True
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 删除图片：{image_id}")
    
    return ResponseModel(
        code=200,
        message="图片已删除"
    )


@router.get("/avatar/{filename}")
async def get_avatar(filename: str):
    """
    获取头像

    返回用户头像图片文件。此接口不需要认证，允许公开访问头像。
    """
    avatar_path = os.path.join(settings.UPLOAD_DIR, "avatars", filename)

    if not os.path.exists(avatar_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 5005, "message": "头像不存在"}
        )

    media_type = "image/jpeg"
    if filename.lower().endswith(".png"):
        media_type = "image/png"

    return FileResponse(
        path=avatar_path,
        media_type=media_type
    )
