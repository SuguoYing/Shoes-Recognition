"""
用户数据模块路由

本模块实现用户数据相关的所有接口：
1. 获取用户资料
2. 更新用户资料
3. 上传头像
4. 获取检测历史
5. 收藏管理（添加/获取/取消/更新备注）
"""

import os
import uuid
import logging
from datetime import datetime
from typing import Optional
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.database import get_db
from app.models.user import User, UserUpdate
from app.models.detection_task import DetectionTask
from app.models.shoe_instance import ShoeInstance
from app.models.user_favorite import UserFavorite, UserFavoriteCreate, UserFavoriteUpdate
from app.models.user_correction import UserCorrection
from app.schemas.common import ResponseModel, PaginatedResponse, PaginationInfo
from app.schemas.user import UserInfo
from app.dependencies import get_current_user
from app.config import settings


router = APIRouter()

logger = logging.getLogger(__name__)


class UserErrorCode:
    """用户相关错误码"""
    USER_NOT_FOUND = (4001, "用户不存在")
    INSTANCE_NOT_FOUND = (4002, "鞋实例不存在")
    FAVORITE_EXISTS = (4003, "已收藏该鞋实例")
    FAVORITE_NOT_FOUND = (4004, "未找到收藏记录")
    AVATAR_TOO_LARGE = (4005, "头像大小超过2MB限制")
    INVALID_IMAGE_FORMAT = (4006, "不支持的图片格式")


@router.get("/profile", response_model=ResponseModel)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户资料
    
    返回当前用户的详细信息和统计数据。
    """
    total_detections = await db.execute(
        select(func.count()).select_from(DetectionTask).where(
            DetectionTask.user_id == current_user.user_id
        )
    )
    total_detections_count = total_detections.scalar() or 0
    
    total_favorites = await db.execute(
        select(func.count()).select_from(UserFavorite).where(
            UserFavorite.user_id == current_user.user_id
        )
    )
    total_favorites_count = total_favorites.scalar() or 0
    
    corrections_submitted = await db.execute(
        select(func.count()).select_from(UserCorrection).where(
            UserCorrection.user_id == current_user.user_id
        )
    )
    corrections_count = corrections_submitted.scalar() or 0
    
    phone_masked = None
    if current_user.phone:
        phone = current_user.phone
        if len(phone) >= 7:
            phone_masked = phone[:3] + "****" + phone[-4:]
        else:
            phone_masked = phone
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "user_id": current_user.user_id,
            "username": current_user.username,
            "email": current_user.email,
            "nickname": current_user.nickname,
            "avatar_url": current_user.avatar_url,
            "phone": phone_masked,
            "stats": {
                "total_detections": total_detections_count,
                "total_favorites": total_favorites_count,
                "corrections_submitted": corrections_count
            },
            "created_at": current_user.created_at.isoformat() if current_user.created_at else None
        }
    )


@router.put("/profile", response_model=ResponseModel)
async def update_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户资料
    
    更新当前用户的昵称和头像URL。
    """
    if update_data.nickname is not None:
        current_user.nickname = update_data.nickname
    if update_data.avatar_url is not None:
        current_user.avatar_url = update_data.avatar_url
    
    current_user.updated_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 更新资料")
    
    return ResponseModel(
        code=200,
        message="资料更新成功",
        data={
            "nickname": current_user.nickname,
            "avatar_url": current_user.avatar_url,
            "updated_at": current_user.updated_at.isoformat() if current_user.updated_at else None
        }
    )


@router.post("/avatar", response_model=ResponseModel)
async def upload_avatar(
    avatar: UploadFile = File(..., description="头像图片"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    上传头像
    
    上传用户头像图片，支持jpg/png格式，最大2MB。
    """
    if not avatar.content_type or avatar.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 4006, "message": "不支持的图片格式，仅支持 jpg/png"}
        )
    
    try:
        content = await avatar.read()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 4003, "message": "图片读取失败"}
        )
    
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 4005, "message": "头像大小超过2MB限制"}
        )
    
    file_extension = avatar.filename.split(".")[-1] if "." in avatar.filename else "jpg"
    avatar_filename = f"{current_user.user_id}.{file_extension}"
    avatar_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(avatar_dir, exist_ok=True)
    avatar_path = os.path.join(avatar_dir, avatar_filename)
    
    try:
        with open(avatar_path, "wb") as f:
            f.write(content)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": 5000, "message": "头像保存失败"}
        )
    
    avatar_url = f"/api/images/avatar/{avatar_filename}"
    current_user.avatar_url = avatar_url
    current_user.updated_at = datetime.utcnow()
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 上传头像")
    
    return ResponseModel(
        code=200,
        message="头像上传成功",
        data={
            "avatar_url": avatar_url
        }
    )


@router.get("/history", response_model=ResponseModel)
async def get_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    status_filter: Optional[str] = Query(None, alias="status", description="状态筛选"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取检测历史
    
    分页获取用户的检测历史记录，支持状态和日期筛选。
    """
    conditions = [DetectionTask.user_id == current_user.user_id]
    
    if status_filter:
        if status_filter not in ["pending", "processing", "completed", "failed", "cancelled"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": 4000, "message": "状态筛选参数无效"}
            )
        conditions.append(DetectionTask.task_status == status_filter)
    
    if start_date:
        conditions.append(DetectionTask.created_at >= start_date)
    if end_date:
        conditions.append(DetectionTask.created_at <= end_date)
    
    count_query = select(func.count()).select_from(DetectionTask)
    for condition in conditions:
        count_query = count_query.where(condition)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = select(DetectionTask).where(*conditions)
    query = query.order_by(desc(DetectionTask.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    items = []
    for task in tasks:
        primary_shoe = None
        if task.total_shoes_detected > 0:
            instance_result = await db.execute(
                select(ShoeInstance).where(
                    ShoeInstance.task_id == task.task_id,
                    ShoeInstance.is_primary == True
                )
            )
            instance = instance_result.scalar_one_or_none()
            if instance:
                primary_shoe = {
                    "instance_id": instance.instance_id,
                    "shoe_type": instance.final_shoe_type,
                    "brand": instance.final_brand,
                    "confidence": float(instance.combined_confidence) if instance.combined_confidence else 0.0
                }
        
        items.append({
            "task_id": task.task_id,
            "status": task.task_status,
            "thumbnail_url": f"/api/images/{task.original_image_id}",
            "primary_shoe": primary_shoe,
            "created_at": task.created_at.isoformat() if task.created_at else None
        })
    
    total_pages = ceil(total / page_size) if total > 0 else 1
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    )


@router.post("/favorites", response_model=ResponseModel)
async def add_favorite(
    favorite_data: UserFavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    添加收藏
    
    收藏指定的鞋实例。
    """
    instance_result = await db.execute(
        select(ShoeInstance).where(ShoeInstance.instance_id == favorite_data.instance_id)
    )
    instance = instance_result.scalar_one_or_none()
    
    if not instance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 4002, "message": "鞋实例不存在"}
        )
    
    existing = await db.execute(
        select(UserFavorite).where(
            UserFavorite.user_id == current_user.user_id,
            UserFavorite.instance_id == favorite_data.instance_id
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": 4003, "message": "已收藏该鞋实例"}
        )
    
    favorite = UserFavorite(
        favorite_id=str(uuid.uuid4()),
        user_id=current_user.user_id,
        instance_id=favorite_data.instance_id,
        favorite_type=favorite_data.favorite_type,
        remark=favorite_data.remark
    )
    db.add(favorite)
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 收藏鞋实例：{favorite_data.instance_id}")
    
    return ResponseModel(
        code=200,
        message="收藏成功",
        data={
            "favorite_id": favorite.favorite_id,
            "created_at": favorite.created_at.isoformat() if favorite.created_at else None
        }
    )


@router.get("/favorites", response_model=ResponseModel)
async def get_favorites(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取收藏列表
    
    分页获取用户收藏的鞋实例列表。
    """
    query = select(UserFavorite).where(UserFavorite.user_id == current_user.user_id)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(UserFavorite.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    favorites = result.scalars().all()
    
    items = []
    for fav in favorites:
        instance_result = await db.execute(
            select(ShoeInstance).where(ShoeInstance.instance_id == fav.instance_id)
        )
        instance = instance_result.scalar_one_or_none()
        
        shoe_info = None
        if instance:
            shoe_info = {
                "shoe_type": instance.final_shoe_type,
                "brand": instance.final_brand,
                "material": instance.final_material,
                "thumbnail_url": f"/api/images/crop/{instance.instance_id}"
            }
        
        items.append({
            "favorite_id": fav.favorite_id,
            "instance_id": fav.instance_id,
            "remark": fav.remark,
            "shoe_info": shoe_info,
            "created_at": fav.created_at.isoformat() if fav.created_at else None
        })
    
    return ResponseModel(
        code=200,
        message="获取成功",
        data={
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    )


@router.delete("/favorites/{favorite_id}", response_model=ResponseModel)
async def remove_favorite(
    favorite_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    取消收藏
    
    删除指定的收藏记录。
    """
    result = await db.execute(
        select(UserFavorite).where(
            UserFavorite.favorite_id == favorite_id,
            UserFavorite.user_id == current_user.user_id
        )
    )
    favorite = result.scalar_one_or_none()
    
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 4004, "message": "未找到收藏记录"}
        )
    
    await db.delete(favorite)
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 取消收藏：{favorite_id}")
    
    return ResponseModel(
        code=200,
        message="已取消收藏"
    )


@router.put("/favorites/{favorite_id}", response_model=ResponseModel)
async def update_favorite_remark(
    favorite_id: str,
    update_data: UserFavoriteUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新收藏备注
    
    更新指定收藏记录的备注信息。
    """
    result = await db.execute(
        select(UserFavorite).where(
            UserFavorite.favorite_id == favorite_id,
            UserFavorite.user_id == current_user.user_id
        )
    )
    favorite = result.scalar_one_or_none()
    
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": 4004, "message": "未找到收藏记录"}
        )
    
    if update_data.remark is not None:
        favorite.remark = update_data.remark
    
    await db.commit()
    
    logger.info(f"用户 {current_user.user_id} 更新收藏备注：{favorite_id}")
    
    return ResponseModel(
        code=200,
        message="备注更新成功"
    )
