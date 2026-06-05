"""
数据模式（Schema）模块

本模块导出所有 Pydantic 数据模式类。
"""

from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserInfo,
    UserUpdate,
    TokenData,
    ChangePassword,
    PasswordReset,
)
from app.schemas.common import ResponseModel, PaginationParams, PaginatedResponse
from app.schemas.recognition import (
    DetectionTaskCreate,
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
)


__all__ = [
    "UserCreate",
    "UserLogin",
    "UserInfo",
    "UserUpdate",
    "TokenData",
    "ChangePassword",
    "PasswordReset",
    "ResponseModel",
    "PaginationParams",
    "PaginatedResponse",
    "DetectionTaskCreate",
    "DetectionTaskCreateResponse",
    "TaskStatusResponse",
    "DetectionResultResponse",
    "ModelDetailsResponse",
    "FeedbackSubmit",
    "CorrectionSubmit",
    "CorrectionResponse",
    "TaskInfo",
    "OriginalImageInfo",
    "ShoeInstanceResult",
    "WashingPlan",
    "AIRecognition",
    "FinalAttributes",
]
