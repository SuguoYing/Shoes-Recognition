import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Optional

import numpy as np
import cv2
from PIL import Image

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

try:
    import pathlib
    temp = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath
    from fastai.vision.all import load_learner
    FASTAI_AVAILABLE = True
except ImportError:
    FASTAI_AVAILABLE = False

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

    _instance = None

    BASE_DIR = Path(__file__).resolve().parent.parent.parent

    DETECTION_MODEL_PATH = BASE_DIR / "models" / "shoe-detection" / "best.pt"
    BRAND_MODEL_PATH = BASE_DIR / "models" / "shoe-brand-detection" / "best.pt"
    CATEGORY_MODEL_PATH = BASE_DIR / "models" / "shoe-type-detection" / "shoes-recognizer-v4.pkl"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self.detection_model = None
        self.brand_model = None
        self.category_model = None
        self.category_names = []

        self.brand_name_map = {
            'adidas': 'Adidas',
            'anta': 'Anta',
            'anta_0_00065': '361°',
            'erke': 'Erke (鸿星尔克)',
            'kappa': 'Kappa',
            'lining': 'Li-Ning (李宁)',
            'nb': 'New Balance',
            'nike': 'Nike',
            'puma': 'Puma',
            'xtep': 'Xtep (特步)'
        }

        self.color_analyzer = ColorAnalyzer()
        self.dirt_analyzer = DirtAnalyzer()
        self.material_analyzer = MaterialAnalyzer()
        self.llm_service = LLMService()

        self._load_models()

    def _load_models(self):
        logger.info("正在加载分析模型...")

        try:
            detection_path = str(self.DETECTION_MODEL_PATH)
            if self.DETECTION_MODEL_PATH.exists():
                self.detection_model = YOLO(detection_path)
                logger.info(f"检测模型加载成功: {detection_path}")
            else:
                logger.warning(f"检测模型未找到: {detection_path}")
        except Exception as e:
            logger.error(f"检测模型加载失败: {e}")

        try:
            brand_path = str(self.BRAND_MODEL_PATH)
            if self.BRAND_MODEL_PATH.exists():
                self.brand_model = YOLO(brand_path)
                logger.info(f"品牌模型加载成功: {brand_path}")
            else:
                logger.warning(f"品牌模型未找到: {brand_path}")
        except Exception as e:
            logger.error(f"品牌模型加载失败: {e}")

        try:
            category_path = str(self.CATEGORY_MODEL_PATH)
            if FASTAI_AVAILABLE and self.CATEGORY_MODEL_PATH.exists():
                self.category_model = load_learner(category_path)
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
        results = []

        logger.info(f"开始分析图片: {image_path}")

        detections = await self._detect_shoes(image_path, confidence_threshold)

        if not detections:
            logger.warning("未检测到鞋子")
            return results

        logger.info(f"检测到 {len(detections)} 只鞋子，开始详细分析")

        for i, detection in enumerate(detections):
            brand_task = self._detect_brand(detection.cropped_image)
            category_task = self._classify_category(detection.cropped_image)
            color_task = self._analyze_colors(detection.cropped_image)
            dirt_task = self._analyze_dirt(detection.cropped_image)
            material_task = self._analyze_material(detection.cropped_image)

            brand, category, colors, dirt, material = await asyncio.gather(
                brand_task, category_task, color_task, dirt_task, material_task
            )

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
        if not self.detection_model:
            logger.warning("检测模型未加载")
            return []

        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")

        results = self.detection_model(image, conf=confidence_threshold)

        detections = []
        for result in results:
            if result.boxes is None:
                continue

            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()

            for box, conf in zip(boxes, confidences):
                x1, y1, x2, y2 = map(int, box)

                h, w = image.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)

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
        if not self.brand_model or cropped_image is None:
            return BrandDetection("未知", 0.0)

        try:
            temp_path = "temp_brand.jpg"
            cv2.imwrite(temp_path, cropped_image)

            results = self.brand_model(temp_path)

            if os.path.exists(temp_path):
                os.remove(temp_path)

            best_brand = "未知"
            best_conf = 0.0
            all_brands = {}

            for result in results:
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes
                    for i, box in enumerate(boxes):
                        conf = float(box.conf.cpu().numpy()[0])
                        cls_id = int(box.cls.cpu().numpy()[0])

                        raw_brand_name = result.names.get(cls_id, f"品牌{cls_id}")
                        brand_name = self.brand_name_map.get(raw_brand_name.lower(), raw_brand_name)

                        all_brands[brand_name] = conf

                        if conf > best_conf:
                            best_conf = conf
                            best_brand = brand_name

            return BrandDetection(best_brand, best_conf, all_brands)

        except Exception as e:
            logger.error(f"品牌检测错误: {e}")
            return BrandDetection("未知", 0.0)

    async def _classify_category(self, cropped_image: np.ndarray) -> CategoryDetection:
        if not self.category_model or cropped_image is None:
            return CategoryDetection("未知", 0.0)

        try:
            temp_path = "temp_category.jpg"
            cv2.imwrite(temp_path, cropped_image)

            try:
                category, idx, probs = self.category_model.predict(temp_path)

                confidence = float(probs[idx])

                all_categories = {}
                vocab = self.category_model.dls.vocab if hasattr(self.category_model, 'dls') else self.category_model.vocab
                for i in range(len(probs)):
                    category_name = str(vocab[i])
                    all_categories[category_name] = float(probs[i])

                return CategoryDetection(str(category), confidence, all_categories)
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
        except Exception as e:
            logger.error(f"类别分类错误: {e}")
            return CategoryDetection("未知", 0.0)

        except Exception as e:
            logger.error(f"类别分类错误: {e}")
            return CategoryDetection("未知", 0.0)

    async def _analyze_colors(self, cropped_image: np.ndarray) -> ColorAnalysis:
        return self.color_analyzer.analyze(cropped_image)

    async def _analyze_dirt(self, cropped_image: np.ndarray) -> DirtAnalysis:
        return self.dirt_analyzer.analyze(cropped_image)

    async def _analyze_material(self, cropped_image: np.ndarray) -> MaterialAnalysis:
        return self.material_analyzer.analyze(cropped_image)

    async def generate_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
        return await self.llm_service.generate_recommendations(analysis)


_shoe_analysis_service: Optional[ShoeAnalysisService] = None


def get_shoe_analysis_service() -> ShoeAnalysisService:
    global _shoe_analysis_service
    if _shoe_analysis_service is None:
        _shoe_analysis_service = ShoeAnalysisService()
    return _shoe_analysis_service
