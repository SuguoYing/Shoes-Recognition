"""
鞋子分析服务模块

本模块是鞋子识别系统的核心服务层，协调所有分析模块完成完整的鞋子分析流程。

核心功能:
    1. 鞋子检测: 使用 YOLO 目标检测模型定位图像中的鞋子
    2. 品牌识别: 使用 YOLO 分类模型识别鞋子品牌
    3. 类别分类: 使用 FastAI ResNet34 模型分类鞋子类型
    4. 颜色分析: 调用 ColorAnalyzer 提取主要颜色
    5. 脏污分析: 调用 DirtAnalyzer 评估脏污程度
    6. 材质分析: 调用 MaterialAnalyzer 识别材质
    7. 建议生成: 调用 LLMService 生成洗涤保养建议

设计模式:
    - 单例模式: ShoeAnalysisService 使用单例模式，确保模型只加载一次
    - 异步编程: 使用 asyncio 实现并发分析，提高处理效率

主要组件:
    - ShoeAnalysisService: 核心服务类
    - get_shoe_analysis_service: 获取服务单例的工厂函数

依赖模型:
    - shoe-detection/best.pt: YOLO 鞋子检测模型
    - shoe-brand-detection/best.pt: YOLO 品牌分类模型
    - shoe-type-detection/shoes-recognizer-v4.pkl: FastAI 类别分类模型
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Optional

import numpy as np
import cv2
from PIL import Image

# ==================== 模型库导入 ====================
# YOLO 目标检测框架
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

# FastAI 深度学习框架
# 注意: Windows 系统需要特殊处理 PosixPath
try:
    import pathlib
    temp = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath
    from fastai.vision.all import load_learner
    FASTAI_AVAILABLE = True
except ImportError:
    FASTAI_AVAILABLE = False

# ==================== 内部模块导入 ====================
from app.services.models import (
    ShoeDetection,
    BrandDetection,
    CategoryDetection,
    ColorAnalysis,
    DirtAnalysis,
    MaterialAnalysis,
    ShoeAnalysisResult,
)
from app.services.color_analyzer import ColorAnalyzer
from app.services.dirt_analyzer import DirtAnalyzer
from app.services.material_analyzer import MaterialAnalyzer
from app.services.llm_service import LLMService


logger = logging.getLogger(__name__)


class ShoeAnalysisService:
    """
    鞋子分析服务类
    
    协调所有分析模块完成完整的鞋子分析流程。
    使用单例模式确保模型只加载一次。
    
    属性:
        detection_model: YOLO 鞋子检测模型
        brand_model: YOLO 品牌分类模型
        category_model: FastAI 类别分类模型
        category_names: 类别名称列表
        brand_name_map: 品牌名称映射表
        color_analyzer: 颜色分析器
        dirt_analyzer: 脏污分析器
        material_analyzer: 材质分析器
        llm_service: LLM 服务
    
    方法:
        analyze_image: 分析图像中的鞋子
        generate_recommendations: 生成洗涤保养建议
    """
    
    # 单例实例
    _instance = None

    # 模型路径配置
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    DETECTION_MODEL_PATH = BASE_DIR / "models" / "shoe-detection" / "best.pt"
    BRAND_MODEL_PATH = BASE_DIR / "models" / "shoe-brand-detection" / "best.pt"
    CATEGORY_MODEL_PATH = BASE_DIR / "models" / "shoe-type-detection" / "shoes-recognizer-v4.pkl"

    def __new__(cls):
        """
        单例模式实现
        
        确保整个应用只创建一个 ShoeAnalysisService 实例，
        避免重复加载模型消耗内存和时间。
        
        返回:
            ShoeAnalysisService 单例实例
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """
        初始化服务
        
        加载所有模型并初始化分析器。
        由于使用单例模式，初始化只执行一次。
        """
        if self._initialized:
            return

        self._initialized = True
        self.detection_model = None
        self.brand_model = None
        self.category_model = None
        self.category_names = []

        # 品牌名称映射表
        # 将模型输出的原始品牌名映射为标准中文名称
        self.brand_name_map = {
            'adidas': 'Adidas',
            'anta': 'Anta',
            'anta_0_00065': '361°',           # 特殊处理: anta_0_00065 实际是 361° 品牌
            'erke': 'Erke (鸿星尔克)',
            'kappa': 'Kappa',
            'lining': 'Li-Ning (李宁)',
            'nb': 'New Balance',
            'nike': 'Nike',
            'puma': 'Puma',
            'xtep': 'Xtep (特步)'
        }

        # 初始化各分析器
        self.color_analyzer = ColorAnalyzer()
        self.dirt_analyzer = DirtAnalyzer()
        self.material_analyzer = MaterialAnalyzer()
        self.llm_service = LLMService()

        # 加载模型
        self._load_models()

    def _load_models(self):
        """
        加载所有分析模型
        
        按顺序加载三个模型:
            1. 鞋子检测模型 (YOLO)
            2. 品牌分类模型 (YOLO)
            3. 类别分类模型 (FastAI ResNet34)
        
        每个模型加载失败不会影响其他模型，
        但会在日志中记录警告信息。
        """
        logger.info("正在加载分析模型...")

        # ==================== 加载鞋子检测模型 ====================
        try:
            detection_path = str(self.DETECTION_MODEL_PATH)
            if self.DETECTION_MODEL_PATH.exists():
                self.detection_model = YOLO(detection_path)
                logger.info(f"检测模型加载成功: {detection_path}")
            else:
                logger.warning(f"检测模型未找到: {detection_path}")
        except Exception as e:
            logger.error(f"检测模型加载失败: {e}")

        # ==================== 加载品牌分类模型 ====================
        try:
            brand_path = str(self.BRAND_MODEL_PATH)
            if self.BRAND_MODEL_PATH.exists():
                self.brand_model = YOLO(brand_path)
                logger.info(f"品牌模型加载成功: {brand_path}")
            else:
                logger.warning(f"品牌模型未找到: {brand_path}")
        except Exception as e:
            logger.error(f"品牌模型加载失败: {e}")

        # ==================== 加载类别分类模型 ====================
        try:
            category_path = str(self.CATEGORY_MODEL_PATH)
            if FASTAI_AVAILABLE and self.CATEGORY_MODEL_PATH.exists():
                self.category_model = load_learner(category_path)
                # 获取类别名称列表
                if hasattr(self.category_model, 'dls'):
                    self.category_names = [str(c) for c in self.category_model.dls.vocab]
                elif hasattr(self.category_model, 'vocab'):
                    self.category_names = [str(c) for c in self.category_model.vocab]
                logger.info(f"类别模型加载成功 (FastAI/ResNet34, {len(self.category_names)}类): {category_path}")
            else:
                if not FASTAI_AVAILABLE:
                    logger.warning(f"FastAI未安装，无法加载类别模型: {category_path}")
                else:
                    logger.warning(f"类别模型文件未找到: {category_path}")
        except Exception as e:
            logger.error(f"类别模型加载失败: {e}")

        logger.info("模型加载完成")

    async def analyze_image(self, image_path: str,
                           confidence_threshold: float = 0.5) -> List[ShoeAnalysisResult]:
        """
        分析图像中的鞋子
        
        完整的分析流程:
            1. 使用 YOLO 检测鞋子位置
            2. 对每只鞋子并发执行:
                - 品牌识别
                - 类别分类
                - 颜色分析
                - 脏污分析
                - 材质分析
            3. 汇总结果
        
        参数:
            image_path: 图像文件路径
            confidence_threshold: 检测置信度阈值，默认 0.5
        
        返回:
            鞋子分析结果列表，每个元素对应一只鞋子
        
        示例:
            service = get_shoe_analysis_service()
            results = await service.analyze_image("shoe.jpg")
            for result in results:
                print(f"品牌: {result.brand.brand}")
                print(f"类别: {result.category.category}")
        """
        results = []

        logger.info(f"开始分析图片: {image_path}")

        # ==================== 步骤 1: 鞋子检测 ====================
        detections = await self._detect_shoes(image_path, confidence_threshold)

        if not detections:
            logger.warning("未检测到鞋子")
            return results

        logger.info(f"检测到 {len(detections)} 只鞋子，开始详细分析")

        # ==================== 步骤 2: 并发分析每只鞋子 ====================
        for i, detection in enumerate(detections):
            # 创建并发任务
            brand_task = self._detect_brand(detection.cropped_image)
            category_task = self._classify_category(detection.cropped_image)
            color_task = self._analyze_colors(detection.cropped_image)
            dirt_task = self._analyze_dirt(detection.cropped_image)
            material_task = self._analyze_material(detection.cropped_image)

            # 并发执行所有分析任务
            brand, category, colors, dirt, material = await asyncio.gather(
                brand_task, category_task, color_task, dirt_task, material_task
            )

            # ==================== 步骤 3: 汇总结果 ====================
            result = ShoeAnalysisResult(
                detection=detection,
                brand=brand,
                category=category,
                colors=colors,
                dirt=dirt,
                material=material,
                condition=self.dirt_analyzer.assess_condition(dirt)
            )

            results.append(result)

        logger.info(f"图片分析完成，共识别 {len(results)} 只鞋子")

        return results

    async def _detect_shoes(self, image_path: str,
                           confidence_threshold: float) -> List[ShoeDetection]:
        """
        检测图像中的鞋子
        
        使用 YOLO 目标检测模型定位鞋子位置。
        
        参数:
            image_path: 图像文件路径
            confidence_threshold: 置信度阈值
        
        返回:
            鞋子检测结果列表，包含边界框、置信度和裁剪图像
        
        算法:
            1. 读取图像
            2. YOLO 推理
            3. 过滤低置信度结果
            4. 裁剪鞋子区域
        """
        if not self.detection_model:
            logger.warning("检测模型未加载")
            return []

        # 读取图像
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")

        # YOLO 推理
        results = self.detection_model(image, conf=confidence_threshold)

        detections = []
        for result in results:
            if result.boxes is None:
                continue

            # 获取边界框和置信度
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()

            for box, conf in zip(boxes, confidences):
                x1, y1, x2, y2 = map(int, box)

                # 确保边界框在图像范围内
                h, w = image.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)

                # 裁剪鞋子区域
                cropped = image[y1:y2, x1:x2]

                detection = ShoeDetection(
                    bbox={
                        'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                        'width': x2 - x1, 'height': y2 - y1
                    },
                    confidence=float(conf),
                    cropped_image=cropped
                )
                detections.append(detection)

        return detections

    async def _detect_brand(self, cropped_image: np.ndarray) -> BrandDetection:
        """
        检测鞋子品牌
        
        使用 YOLO 分类模型识别品牌。
        
        参数:
            cropped_image: 裁剪后的鞋子图像
        
        返回:
            BrandDetection 对象，包含品牌名称和置信度
        
        注意:
            由于 YOLO 模型需要文件路径作为输入，
            这里临时保存图像到文件，推理后删除。
        """
        if not self.brand_model or cropped_image is None:
            return BrandDetection("未知", 0.0)

        try:
            # 临时保存图像
            temp_path = "temp_brand.jpg"
            cv2.imwrite(temp_path, cropped_image)

            # YOLO 推理
            results = self.brand_model(temp_path)

            # 删除临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)

            best_brand = "未知"
            best_conf = 0.0
            all_brands = {}

            # 解析结果
            for result in results:
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes
                    for i, box in enumerate(boxes):
                        conf = float(box.conf.cpu().numpy()[0])
                        cls_id = int(box.cls.cpu().numpy()[0])

                        # 获取原始品牌名并映射为标准名称
                        raw_brand_name = result.names.get(cls_id, f"品牌{cls_id}")
                        brand_name = self.brand_name_map.get(raw_brand_name.lower(), raw_brand_name)

                        all_brands[brand_name] = conf

                        # 更新最佳结果
                        if conf > best_conf:
                            best_conf = conf
                            best_brand = brand_name

            return BrandDetection(best_brand, best_conf, all_brands)

        except Exception as e:
            logger.error(f"品牌检测错误: {e}")
            return BrandDetection("未知", 0.0)

    async def _classify_category(self, cropped_image: np.ndarray) -> CategoryDetection:
        """
        分类鞋子类别
        
        使用 FastAI ResNet34 模型分类鞋子类型。
        
        参数:
            cropped_image: 裁剪后的鞋子图像
        
        返回:
            CategoryDetection 对象，包含类别名称和置信度
        
        支持的类别:
            运动鞋、板鞋、休闲鞋、跑步鞋、篮球鞋、足球鞋等
        """
        if not self.category_model or cropped_image is None:
            return CategoryDetection("未知", 0.0)

        try:
            # 临时保存图像
            temp_path = "temp_category.jpg"
            cv2.imwrite(temp_path, cropped_image)

            try:
                # FastAI 推理
                category, idx, probs = self.category_model.predict(temp_path)

                confidence = float(probs[idx])

                # 构建所有类别的置信度字典
                all_categories = {}
                vocab = self.category_model.dls.vocab if hasattr(self.category_model, 'dls') else self.category_model.vocab
                for i in range(len(probs)):
                    category_name = str(vocab[i])
                    all_categories[category_name] = float(probs[i])

                return CategoryDetection(str(category), confidence, all_categories)
            finally:
                # 确保删除临时文件
                if os.path.exists(temp_path):
                    os.remove(temp_path)
        except Exception as e:
            logger.error(f"类别分类错误: {e}")
            return CategoryDetection("未知", 0.0)

    async def _analyze_colors(self, cropped_image: np.ndarray) -> ColorAnalysis:
        """
        分析鞋子颜色
        
        委托给 ColorAnalyzer 进行颜色分析。
        
        参数:
            cropped_image: 裁剪后的鞋子图像
        
        返回:
            ColorAnalysis 对象
        """
        return self.color_analyzer.analyze(cropped_image)

    async def _analyze_dirt(self, cropped_image: np.ndarray) -> DirtAnalysis:
        """
        分析鞋子脏污程度
        
        委托给 DirtAnalyzer 进行脏污分析。
        
        参数:
            cropped_image: 裁剪后的鞋子图像
        
        返回:
            DirtAnalysis 对象
        """
        return self.dirt_analyzer.analyze(cropped_image)

    async def _analyze_material(self, cropped_image: np.ndarray) -> MaterialAnalysis:
        """
        分析鞋子材质
        
        委托给 MaterialAnalyzer 进行材质分析。
        
        参数:
            cropped_image: 裁剪后的鞋子图像
        
        返回:
            MaterialAnalysis 对象
        """
        return self.material_analyzer.analyze(cropped_image)

    async def generate_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
        """
        生成洗涤保养建议
        
        委托给 LLMService 生成建议。
        
        参数:
            analysis: 鞋子分析结果
        
        返回:
            包含洗涤建议和保养建议的字典
        """
        return await self.llm_service.generate_recommendations(analysis)


# ==================== 全局单例 ====================
_shoe_analysis_service: Optional[ShoeAnalysisService] = None


def get_shoe_analysis_service() -> ShoeAnalysisService:
    """
    获取鞋子分析服务单例
    
    工厂函数，确保全局只创建一个服务实例。
    
    返回:
        ShoeAnalysisService 单例实例
    
    示例:
        service = get_shoe_analysis_service()
        results = await service.analyze_image("shoe.jpg")
    """
    global _shoe_analysis_service
    if _shoe_analysis_service is None:
        _shoe_analysis_service = ShoeAnalysisService()
    return _shoe_analysis_service
