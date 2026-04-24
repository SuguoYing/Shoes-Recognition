"""
服务层模块

本模块导出所有业务服务类，供其他模块统一导入使用。

服务分类：
    AI 模型服务：
        - ShoeAnalysisService: 综合鞋子分析服务（检测、品牌识别、分类、颜色分析、脏污检测）

    大模型服务：
        - OpenAIService: OpenAI API 调用服务

使用示例：
    from app.services import get_shoe_analysis_service

    # 使用分析服务
    analyzer = get_shoe_analysis_service()
    analysis = await analyzer.analyze_image("shoe.jpg")
"""

from app.services.shoe_analysis_service import (
    ShoeAnalysisService,
    get_shoe_analysis_service,
    ShoeAnalysisResult,
    ShoeDetection,
    BrandDetection,
    CategoryDetection,
    ColorAnalysis,
    DirtAnalysis
)
from app.services.openai_service import (
    OpenAIService,
    get_openai_service,
    chat_with_ai,
    ChatMessage
)


__all__ = [
    # 分析服务
    "ShoeAnalysisService",
    "get_shoe_analysis_service",
    "ShoeAnalysisResult",
    "ShoeDetection",
    "BrandDetection",
    "CategoryDetection",
    "ColorAnalysis",
    "DirtAnalysis",

    # OpenAI 服务
    "OpenAIService",
    "get_openai_service",
    "chat_with_ai",
    "ChatMessage"
]
