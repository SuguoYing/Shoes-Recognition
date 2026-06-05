"""
鞋子分析数据模型模块

本模块定义了鞋子识别和分析过程中使用的所有数据结构。
使用 Python 的 dataclass 装饰器来简化数据类的定义。

主要数据结构:
    - ShoeDetection: 鞋子检测结果（边界框、置信度、裁剪图像）
    - BrandDetection: 品牌检测结果
    - CategoryDetection: 类别分类结果
    - ColorAnalysis: 颜色分析结果
    - DirtAnalysis: 脏污分析结果
    - MaterialAnalysis: 材质分析结果
    - ShoeAnalysisResult: 完整的鞋子分析结果（聚合以上所有结果）
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
import numpy as np


@dataclass
class ShoeDetection:
    """
    鞋子检测结果数据类
    
    存储单只鞋子的检测信息，包括边界框坐标、检测置信度和裁剪后的图像。
    
    属性:
        bbox: 边界框字典，包含以下键:
            - x1, y1: 左上角坐标
            - x2, y2: 右下角坐标
            - width: 边界框宽度
            - height: 边界框高度
        confidence: YOLO 检测置信度，范围 [0, 1]
        cropped_image: 裁剪后的鞋子图像 (numpy.ndarray)，用于后续分析
    
    示例:
        detection = ShoeDetection(
            bbox={'x1': 100, 'y1': 200, 'x2': 300, 'y2': 400, 'width': 200, 'height': 200},
            confidence=0.95,
            cropped_image=cropped_array
        )
    """
    bbox: Dict[str, float]
    confidence: float
    cropped_image: Optional[np.ndarray] = None


@dataclass
class BrandDetection:
    """
    品牌检测结果数据类
    
    存储鞋子品牌的识别结果，支持多品牌概率分布。
    
    属性:
        brand: 识别出的品牌名称（如 "Nike", "Adidas", "李宁" 等）
        confidence: 最高置信度品牌的置信度值，范围 [0, 1]
        all_brands: 所有候选品牌及其置信度的字典
                   例如: {"Nike": 0.85, "Adidas": 0.10, "Puma": 0.05}
    
    示例:
        brand = BrandDetection(
            brand="Nike",
            confidence=0.92,
            all_brands={"Nike": 0.92, "Adidas": 0.05, "Puma": 0.03}
        )
    """
    brand: str
    confidence: float
    all_brands: Dict[str, float] = field(default_factory=dict)


@dataclass
class CategoryDetection:
    """
    类别分类结果数据类
    
    存储鞋子类型（如运动鞋、皮鞋、帆布鞋等）的分类结果。
    使用 FastAI ResNet34 模型进行分类。
    
    属性:
        category: 识别出的鞋子类别名称
        confidence: 最高置信度类别的置信度值，范围 [0, 1]
        all_categories: 所有候选类别及其置信度的字典
                       例如: {"运动鞋": 0.88, "休闲鞋": 0.08, "板鞋": 0.04}
    
    示例:
        category = CategoryDetection(
            category="运动鞋",
            confidence=0.88,
            all_categories={"运动鞋": 0.88, "休闲鞋": 0.08}
        )
    """
    category: str
    confidence: float
    all_categories: Dict[str, float] = field(default_factory=dict)


@dataclass
class ColorAnalysis:
    """
    颜色分析结果数据类
    
    存储鞋子颜色分析的结果，使用 KMeans 聚类和 HSV 颜色空间分析。
    
    属性:
        dominant_colors: 主要颜色列表，每个元素为 (颜色名称, 占比) 元组
                        例如: [("白色", 0.45), ("黑色", 0.35), ("红色", 0.20)]
        primary_color: 主要颜色名称（占比最高的颜色）
        color_palette: 颜色调色板，KMeans 聚类中心的 RGB 值列表
                      例如: [(255, 255, 255), (0, 0, 0), (200, 50, 50)]
    
    示例:
        colors = ColorAnalysis(
            dominant_colors=[("白色", 0.45), ("黑色", 0.35)],
            primary_color="白色",
            color_palette=[(255, 255, 255), (0, 0, 0)]
        )
    """
    dominant_colors: List[Tuple[str, float]]
    primary_color: str
    color_palette: List[Tuple[int, int, int]]


@dataclass
class DirtAnalysis:
    """
    脏污分析结果数据类
    
    存储鞋子脏污程度的分析结果，采用多维度融合评分算法。
    
    评分维度:
        1. 颜色掩膜脏污占比 (权重 0.5)
        2. 边缘纹理方差评分 (权重 0.25)
        3. 局部灰度不均匀度 (权重 0.25)
    
    属性:
        dirt_level: 脏污等级，可选值:
                   - "clean": 干净 (score < 0.05)
                   - "light": 轻微脏污 (0.05 ≤ score < 0.15)
                   - "moderate": 中度脏污 (0.15 ≤ score < 0.30)
                   - "heavy": 重度脏污 (score ≥ 0.30)
        dirt_score: 综合脏污评分，范围 [0, 1]
        dirt_areas: 污渍区域列表，每个元素为包含位置和面积的字典
                   例如: [{'x': 50, 'y': 80, 'width': 30, 'height': 25, 'area': 750}]
        has_stains: 是否存在明显污渍（布尔值）
    
    示例:
        dirt = DirtAnalysis(
            dirt_level="moderate",
            dirt_score=0.22,
            dirt_areas=[{'x': 50, 'y': 80, 'width': 30, 'height': 25, 'area': 750}],
            has_stains=True
        )
    """
    dirt_level: str
    dirt_score: float
    dirt_areas: List[Dict[str, Any]]
    has_stains: bool


@dataclass
class MaterialAnalysis:
    """
    材质分析结果数据类
    
    存储鞋子材质的识别结果，采用 7 维特征向量模板匹配算法。
    
    特征维度:
        1. texture: 纹理度（灰度标准差）
        2. gloss: 光泽度（高亮像素占比）
        3. roughness: 粗糙度（Laplacian 方差）
        4. weave: 编织度（FFT 中频能量比）
        5. smoothness: 平滑度（与高斯模糊的差异）
        6. color_uniformity: 颜色均匀度
        7. edge_density: 边缘密度
    
    属性:
        material: 识别出的材质名称，可选值:
                 - "网面/织物"
                 - "皮革"
                 - "合成革/PU"
                 - "帆布"
                 - "麂皮/绒面"
                 - "橡胶"
                 - "混合材质" (置信度 < 0.3 时)
        confidence: 材质识别置信度，范围 [0, 1]
        all_materials: 所有候选材质及其匹配分数的字典
    
    示例:
        material = MaterialAnalysis(
            material="网面/织物",
            confidence=0.78,
            all_materials={"网面/织物": 0.78, "帆布": 0.15, "皮革": 0.07}
        )
    """
    material: str
    confidence: float
    all_materials: Dict[str, float] = field(default_factory=dict)


@dataclass
class ShoeAnalysisResult:
    """
    完整的鞋子分析结果数据类
    
    聚合所有分析模块的结果，形成完整的鞋子分析报告。
    这是整个分析流程的最终输出数据结构。
    
    属性:
        detection: 鞋子检测结果 (ShoeDetection)
        brand: 品牌检测结果 (BrandDetection)
        category: 类别分类结果 (CategoryDetection)
        colors: 颜色分析结果 (ColorAnalysis)
        dirt: 脏污分析结果 (DirtAnalysis)
        material: 材质分析结果 (MaterialAnalysis)
        condition: 鞋子成色状态，基于脏污程度评估，可选值:
                  - "excellent": 优秀 (clean)
                  - "good": 良好 (light)
                  - "fair": 一般 (moderate)
                  - "poor": 较差 (heavy)
        washing_recommendation: 洗涤建议文本（由 LLM 生成）
        care_recommendation: 保养建议文本（由 LLM 生成）
    
    示例:
        result = ShoeAnalysisResult(
            detection=detection,
            brand=brand,
            category=category,
            colors=colors,
            dirt=dirt,
            material=material,
            condition="good"
        )
    """
    detection: ShoeDetection
    brand: BrandDetection
    category: CategoryDetection
    colors: ColorAnalysis
    dirt: DirtAnalysis
    material: MaterialAnalysis
    condition: str = "unknown"
    washing_recommendation: Optional[str] = None
    care_recommendation: Optional[str] = None
