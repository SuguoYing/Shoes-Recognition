"""
数据模型模块

本模块导出所有数据库模型类，供其他模块统一导入使用。

模型分类：
    用户相关：
        - User: 用户表

    图片相关：
        - Image: 图片资源表

    检测相关：
        - DetectionTask: 检测任务主表
        - UserSupplement: 用户补充信息表
        - ShoeInstance: 鞋实例表
        - ModelInference: 子模型推理结果表
        - LLMSuggestion: 大模型建议表
        - UserCorrection: 用户纠正表

    收藏相关：
        - UserFavorite: 用户收藏表

使用示例：
    from app.models import (
        User, Image, DetectionTask, UserSupplement,
        ShoeInstance, ModelInference, LLMSuggestion,
        UserCorrection, UserFavorite
    )
"""

from app.models.user import (
    User,
    UserCreate,
    UserLogin,
    UserUpdate,
    UserResponse,
    Token,
    TokenPayload,
)
from app.models.image import (
    Image,
    ImageCreate,
    ImageUpdate,
    ImageResponse,
)
from app.models.detection_task import (
    DetectionTask,
    DetectionTaskCreate,
    DetectionTaskUpdate,
    DetectionTaskResponse,
)
from app.models.user_supplement import (
    UserSupplement,
    UserSupplementCreate,
    UserSupplementUpdate,
    UserSupplementResponse,
)
from app.models.shoe_instance import (
    ShoeInstance,
    ShoeInstanceCreate,
    ShoeInstanceUpdate,
    ShoeInstanceResponse,
)
from app.models.model_inference import (
    ModelInference,
    ModelInferenceCreate,
    ModelInferenceResponse,
)
from app.models.llm_suggestion import (
    LLMSuggestion,
    LLMSuggestionCreate,
    LLMSuggestionUpdate,
    LLMSuggestionResponse,
)
from app.models.user_correction import (
    UserCorrection,
    UserCorrectionCreate,
    UserCorrectionResponse,
)
from app.models.user_favorite import (
    UserFavorite,
    UserFavoriteCreate,
    UserFavoriteUpdate,
    UserFavoriteResponse,
)
from app.models.model_registry import (
    ModelRegistry,
    ModelRegistryCreate,
    ModelRegistryUpdate,
    ModelRegistryResponse,
)


__all__ = [
    "User",
    "UserCreate",
    "UserLogin",
    "UserUpdate",
    "UserResponse",
    "Token",
    "TokenPayload",
    "Image",
    "ImageCreate",
    "ImageUpdate",
    "ImageResponse",
    "DetectionTask",
    "DetectionTaskCreate",
    "DetectionTaskUpdate",
    "DetectionTaskResponse",
    "UserSupplement",
    "UserSupplementCreate",
    "UserSupplementUpdate",
    "UserSupplementResponse",
    "ShoeInstance",
    "ShoeInstanceCreate",
    "ShoeInstanceUpdate",
    "ShoeInstanceResponse",
    "ModelInference",
    "ModelInferenceCreate",
    "ModelInferenceResponse",
    "LLMSuggestion",
    "LLMSuggestionCreate",
    "LLMSuggestionUpdate",
    "LLMSuggestionResponse",
    "UserCorrection",
    "UserCorrectionCreate",
    "UserCorrectionResponse",
    "UserFavorite",
    "UserFavoriteCreate",
    "UserFavoriteUpdate",
    "UserFavoriteResponse",
    "ModelRegistry",
    "ModelRegistryCreate",
    "ModelRegistryUpdate",
    "ModelRegistryResponse",
]
