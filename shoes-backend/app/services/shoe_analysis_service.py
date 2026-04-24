"""
智能鞋子分析服务

整合多个AI模型和传统图像处理方法，提供全面的鞋子分析：
1. YOLO鞋子检测 (shoe_detection_final2/best.pt)
2. 品牌识别 (brand10_optimized/best.pt)
3. 类别分类 (ResNet shoes-recognizer-v4.pth)
4. 传统图像分析 (颜色、脏污程度)
5. 大模型API调用 (洗涤建议)

处理流程：
    图片 → 鞋子检测 → 切割 → [品牌识别 + 类别分类 + 图像分析] → 大模型 → 建议
"""

import os
import io
import base64
import asyncio
import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np
from PIL import Image
import cv2
from collections import Counter

# AI模型导入
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

try:
    import torch
    import torch.nn as nn
    from torchvision import transforms, models
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    import pathlib
    temp = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath
    from fastai.vision.all import load_learner
    FASTAI_AVAILABLE = True
except ImportError:
    FASTAI_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.config import settings


@dataclass
class ShoeDetection:
    """鞋子检测结果"""
    bbox: Dict[str, float]  # 边界框 {x1, y1, x2, y2, width, height}
    confidence: float
    cropped_image: Optional[np.ndarray] = None  # 切割后的图片


@dataclass
class BrandDetection:
    """品牌检测结果"""
    brand: str
    confidence: float
    all_brands: Dict[str, float] = field(default_factory=dict)


@dataclass
class CategoryDetection:
    """类别检测结果"""
    category: str
    confidence: float
    all_categories: Dict[str, float] = field(default_factory=dict)


@dataclass
class ColorAnalysis:
    """颜色分析结果"""
    dominant_colors: List[Tuple[str, float]]  # [(颜色名, 占比), ...]
    primary_color: str
    color_palette: List[Tuple[int, int, int]]  # RGB值列表


@dataclass
class DirtAnalysis:
    """脏污分析结果"""
    dirt_level: str  # 'clean', 'light', 'moderate', 'heavy'
    dirt_score: float  # 0-1
    dirt_areas: List[Dict[str, Any]]  # 脏污区域列表
    has_stains: bool


@dataclass
class MaterialAnalysis:
    """材质分析结果"""
    material: str  # 主要材质
    confidence: float  # 置信度
    all_materials: Dict[str, float] = field(default_factory=dict)  # 所有材质的可能性


@dataclass
class ShoeAnalysisResult:
    """完整的鞋子分析结果"""
    # 检测信息
    detection: ShoeDetection
    
    # 识别结果
    brand: BrandDetection
    category: CategoryDetection
    
    # 图像分析
    colors: ColorAnalysis
    dirt: DirtAnalysis
    material: MaterialAnalysis
    
    # 综合信息
    condition: str = "unknown"
    
    # 建议
    washing_recommendation: Optional[str] = None
    care_recommendation: Optional[str] = None


class ShoeAnalysisService:
    """
    智能鞋子分析服务
    
    整合多个模型提供全面的鞋子分析
    """
    
    _instance = None
    
    # 日志记录器
    logger = logging.getLogger(__name__)
    
    # 获取项目根目录
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    
    # 模型路径配置（相对于项目根目录）
    DETECTION_MODEL_PATH = BASE_DIR / "models" / "shoe-detection" / "best.pt"
    BRAND_MODEL_PATH = BASE_DIR / "models" / "shoe-brand-detection" / "best.pt"
    CATEGORY_MODEL_PATH = BASE_DIR / "models" / "shoe-type-detection" / "shoes-recognizer-v4.pkl"
    
    def __new__(cls):
        """单例模式"""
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
        self.category_model_type = None
        
        # 类别映射（从fastai模型动态加载）
        self.category_names = []
        
        # 品牌映射（根据 YOLO 训练数据 - shoe-brand-detection/data.yaml）
        # names: ['adidas', 'anta', 'anta_0_00065', 'erke', 'kappa', 'lining', 'nb', 'nike', 'puma', 'xtep']
        self.brand_names = [
            "Adidas", "Anta", "Anta", "Erke", "Kappa", 
            "Li-Ning", "New Balance", "Nike", "Puma", "Xtep"
        ]
        
        # 品牌名称映射（YOLO 模型输出 -> 中文显示）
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
        
        self._load_models()
    
    def _load_models(self):
        """加载所有模型"""
        self.logger.info("正在加载分析模型...")
        
        # 1. 加载鞋子检测模型
        try:
            detection_path = str(self.DETECTION_MODEL_PATH)
            if self.DETECTION_MODEL_PATH.exists():
                self.detection_model = YOLO(detection_path)
                self.logger.info(f"检测模型加载成功: {detection_path}")
            else:
                self.logger.warning(f"检测模型未找到: {detection_path}")
        except Exception as e:
            self.logger.error(f"检测模型加载失败: {e}")
        
        # 2. 加载品牌检测模型
        try:
            brand_path = str(self.BRAND_MODEL_PATH)
            if self.BRAND_MODEL_PATH.exists():
                self.brand_model = YOLO(brand_path)
                self.logger.info(f"品牌模型加载成功: {brand_path}")
            else:
                self.logger.warning(f"品牌模型未找到: {brand_path}")
        except Exception as e:
            self.logger.error(f"品牌模型加载失败: {e}")
        
        # 3. 加载类别分类模型 (fastai ResNet)
        try:
            category_path = str(self.CATEGORY_MODEL_PATH)
            if FASTAI_AVAILABLE and self.CATEGORY_MODEL_PATH.exists():
                self.category_model = load_learner(category_path)
                self.category_model_type = 'fastai'
                # 从模型中获取类别名称
                if hasattr(self.category_model, 'dls'):
                    self.category_names = [str(c) for c in self.category_model.dls.vocab]
                elif hasattr(self.category_model, 'vocab'):
                    self.category_names = [str(c) for c in self.category_model.vocab]
                self.logger.info(f"类别模型加载成功 (fastai): {category_path}")
            else:
                self.logger.warning(f"类别模型未找到或依赖未安装: {category_path}")
                self.category_model_type = None
        except Exception as e:
            self.logger.error(f"类别模型加载失败: {e}")
            self.category_model_type = None
        
        self.logger.info("模型加载完成")
    
    def _load_resnet_model(self) -> nn.Module:
        """加载ResNet分类模型"""
        # 创建ResNet50模型
        model = models.resnet50(pretrained=False)
        
        # 修改最后一层以匹配类别数
        num_features = model.fc.in_features
        model.fc = nn.Linear(num_features, len(self.category_names))
        
        # 加载训练好的权重
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        checkpoint = torch.load(self.CATEGORY_MODEL_PATH, map_location=device)
        
        # 处理不同的checkpoint格式
        if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model = model.to(device)
        model.eval()
        
        return model
    
    async def analyze_image(self, image_path: str, 
                           confidence_threshold: float = 0.5) -> List[ShoeAnalysisResult]:
        """
        分析图片中的鞋子
        
        Args:
            image_path: 图片路径
            confidence_threshold: 置信度阈值
            
        Returns:
            分析结果列表（可能有多只鞋子）
        """
        results = []
        
        self.logger.info(f"开始分析图片: {image_path}")
        
        # 1. 检测鞋子
        detections = await self._detect_shoes(image_path, confidence_threshold)
        
        if not detections:
            self.logger.warning("未检测到鞋子")
            return results
        
        self.logger.info(f"检测到 {len(detections)} 只鞋子，开始详细分析")
        
        # 2. 对每只鞋子进行详细分析
        for i, detection in enumerate(detections):
            # 并行执行多个分析任务
            brand_task = self._detect_brand(detection.cropped_image)
            category_task = self._classify_category(detection.cropped_image)
            color_task = self._analyze_colors(detection.cropped_image)
            dirt_task = self._analyze_dirt(detection.cropped_image)
            material_task = self._analyze_material(detection.cropped_image)
            
            # 等待所有任务完成
            brand, category, colors, dirt, material = await asyncio.gather(
                brand_task, category_task, color_task, dirt_task, material_task
            )
            
            # 整合结果
            result = ShoeAnalysisResult(
                detection=detection,
                brand=brand,
                category=category,
                colors=colors,
                dirt=dirt,
                material=material,
                condition=self._assess_condition(dirt, detection.confidence)
            )
            
            results.append(result)
        
        self.logger.info(f"图片分析完成，共识别 {len(results)} 只鞋子")
        
        return results
    
    async def _detect_shoes(self, image_path: str, 
                           confidence_threshold: float) -> List[ShoeDetection]:
        """检测图片中的鞋子并切割"""
        if not self.detection_model:
            self.logger.warning("检测模型未加载")
            return []
        
        # 读取图片
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        # 运行检测
        results = self.detection_model(image, conf=confidence_threshold)
        
        detections = []
        for result in results:
            if result.boxes is None:
                continue
            
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            
            for box, conf in zip(boxes, confidences):
                x1, y1, x2, y2 = map(int, box)
                
                # 确保坐标在图片范围内
                h, w = image.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                
                # 切割鞋子区域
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
        """检测鞋子品牌"""
        if not self.brand_model or cropped_image is None:
            return BrandDetection("未知", 0.0)
        
        try:
            # 保存临时图片
            temp_path = "temp_brand.jpg"
            cv2.imwrite(temp_path, cropped_image)
            
            # 运行品牌检测
            results = self.brand_model(temp_path)
            
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            # 解析结果
            best_brand = "未知"
            best_conf = 0.0
            all_brands = {}
            
            for result in results:
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes
                    for i, box in enumerate(boxes):
                        conf = float(box.conf.cpu().numpy()[0])
                        cls_id = int(box.cls.cpu().numpy()[0])
                        
                        # 获取原始品牌名称（来自 YOLO 模型）
                        raw_brand_name = result.names.get(cls_id, f"品牌{cls_id}")
                        
                        # 转换为友好的中文名称
                        brand_name = self.brand_name_map.get(raw_brand_name.lower(), raw_brand_name)
                        
                        all_brands[brand_name] = conf
                        
                        if conf > best_conf:
                            best_conf = conf
                            best_brand = brand_name
            
            return BrandDetection(best_brand, best_conf, all_brands)
            
        except Exception as e:
            self.logger.error(f"品牌检测错误: {e}")
            return BrandDetection("未知", 0.0)
    
    async def _classify_category(self, cropped_image: np.ndarray) -> CategoryDetection:
        """分类鞋子类别"""
        if not self.category_model or cropped_image is None:
            return CategoryDetection("未知", 0.0)
        
        try:
            if self.category_model_type == 'fastai':
                return await self._classify_category_fastai(cropped_image)
            else:
                return await self._classify_category_pytorch(cropped_image)
        except Exception as e:
            self.logger.error(f"类别分类错误: {e}")
            return CategoryDetection("未知", 0.0)
    
    async def _classify_category_fastai(self, cropped_image: np.ndarray) -> CategoryDetection:
        """使用 fastai 模型分类鞋子类别"""
        temp_path = "temp_category.jpg"
        cv2.imwrite(temp_path, cropped_image)
        
        try:
            # 使用 fastai 的 predict 方法，返回 (category, idx, probs)
            category, idx, probs = self.category_model.predict(temp_path)
            
            # 获取置信度
            confidence = float(probs[idx])
            
            # 获取所有类别的概率分布
            all_categories = {}
            vocab = self.category_model.dls.vocab if hasattr(self.category_model, 'dls') else self.category_model.vocab
            for i in range(len(probs)):
                category_name = str(vocab[i])
                all_categories[category_name] = float(probs[i])
            
            return CategoryDetection(str(category), confidence, all_categories)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    async def _classify_category_pytorch(self, cropped_image: np.ndarray) -> CategoryDetection:
        """使用PyTorch模型分类鞋子类别"""
        if not self.category_model or cropped_image is None:
            return CategoryDetection("未知", 0.0)
        
        try:
            # 预处理图片
            transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                   std=[0.229, 0.224, 0.225])
            ])
            
            # 转换图片
            pil_image = Image.fromarray(cv2.cvtColor(cropped_image, cv2.COLOR_BGR2RGB))
            input_tensor = transform(pil_image).unsqueeze(0)
            
            # 推理
            device = next(self.category_model.parameters()).device
            input_tensor = input_tensor.to(device)
            
            with torch.no_grad():
                outputs = self.category_model(input_tensor)
                probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
            
            # 获取最高概率的类别
            top_prob, top_idx = torch.max(probabilities, dim=0)
            
            # 获取所有类别的概率
            all_categories = {
                self.category_names[i]: float(probabilities[i])
                for i in range(len(self.category_names))
            }
            
            category = self.category_names[top_idx.item()]
            confidence = float(top_prob)
            
            return CategoryDetection(category, confidence, all_categories)
            
        except Exception as e:
            self.logger.error(f"类别分类错误: {e}")
            return CategoryDetection("未知", 0.0)
    
    async def _analyze_colors(self, cropped_image: np.ndarray) -> ColorAnalysis:
        """分析鞋子颜色"""
        if cropped_image is None:
            return ColorAnalysis([], "未知", [])
        
        try:
            # 转换到RGB
            rgb_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2RGB)
            
            # 重塑为像素列表
            pixels = rgb_image.reshape(-1, 3)
            
            # 使用K-means聚类找出主要颜色
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
            kmeans.fit(pixels)
            
            # 获取聚类中心（主要颜色）
            colors = kmeans.cluster_centers_.astype(int)
            labels = kmeans.labels_
            
            # 计算每种颜色的占比
            color_counts = Counter(labels)
            total_pixels = len(labels)
            
            # 颜色名称映射（简化版）
            def get_color_name(rgb):
                r, g, b = rgb
                if r > 200 and g > 200 and b > 200:
                    return "白色"
                elif r < 50 and g < 50 and b < 50:
                    return "黑色"
                elif r > 150 and g < 100 and b < 100:
                    return "红色"
                elif r < 100 and g > 150 and b < 100:
                    return "绿色"
                elif r < 100 and g < 100 and b > 150:
                    return "蓝色"
                elif r > 200 and g > 200 and b < 100:
                    return "黄色"
                elif r > 150 and g < 100 and b > 150:
                    return "紫色"
                elif r > 200 and g > 100 and b < 100:
                    return "橙色"
                elif r > 150 and g > 150 and b < 150:
                    return "米色"
                elif r < 100 and g < 100 and b < 100:
                    return "深灰色"
                else:
                    return "灰色"
            
            # 排序颜色（按占比）
            dominant_colors = []
            for i, color in enumerate(colors):
                ratio = color_counts[i] / total_pixels
                color_name = get_color_name(color)
                dominant_colors.append((color_name, ratio))
            
            dominant_colors.sort(key=lambda x: x[1], reverse=True)
            
            return ColorAnalysis(
                dominant_colors=dominant_colors[:3],
                primary_color=dominant_colors[0][0] if dominant_colors else "未知",
                color_palette=[tuple(c) for c in colors]
            )
            
        except Exception as e:
            self.logger.error(f"颜色分析错误: {e}")
            return ColorAnalysis([], "未知", [])
    
    async def _analyze_dirt(self, cropped_image: np.ndarray) -> DirtAnalysis:
        """分析脏污程度"""
        if cropped_image is None:
            return DirtAnalysis("unknown", 0.0, [], False)
        
        try:
            # 转换到HSV色彩空间
            hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)
            
            # 定义脏污颜色范围（褐色、灰色等）
            # 褐色范围
            lower_brown = np.array([10, 50, 50])
            upper_brown = np.array([30, 255, 200])
            
            # 灰色/黑色范围
            lower_gray = np.array([0, 0, 0])
            upper_gray = np.array([180, 50, 150])
            
            # 创建掩码
            mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)
            mask_gray = cv2.inRange(hsv, lower_gray, upper_gray)
            mask = cv2.bitwise_or(mask_brown, mask_gray)
            
            # 形态学操作去除噪点
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            
            # 计算脏污比例
            dirt_pixels = np.sum(mask > 0)
            total_pixels = mask.size
            dirt_ratio = dirt_pixels / total_pixels
            
            # 判断脏污程度
            if dirt_ratio < 0.05:
                dirt_level = "clean"
                level_name = "干净"
            elif dirt_ratio < 0.15:
                dirt_level = "light"
                level_name = "轻微脏污"
            elif dirt_ratio < 0.30:
                dirt_level = "moderate"
                level_name = "中度脏污"
            else:
                dirt_level = "heavy"
                level_name = "重度脏污"
            
            # 查找脏污区域
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            dirt_areas = []
            
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area > 100:  # 过滤小噪点
                    x, y, w, h = cv2.boundingRect(cnt)
                    dirt_areas.append({
                        'x': x, 'y': y, 'width': w, 'height': h,
                        'area': area
                    })
            
            return DirtAnalysis(
                dirt_level=dirt_level,
                dirt_score=dirt_ratio,
                dirt_areas=dirt_areas[:5],  # 只保留前5个区域
                has_stains=len(dirt_areas) > 0
            )
            
        except Exception as e:
            self.logger.error(f"脏污分析错误: {e}")
            return DirtAnalysis("unknown", 0.0, [], False)
    
    def _assess_condition(self, dirt: DirtAnalysis, confidence: float) -> str:
        """评估鞋子整体状况"""
        if dirt.dirt_level == "clean":
            return "excellent"
        elif dirt.dirt_level == "light":
            return "good"
        elif dirt.dirt_level == "moderate":
            return "fair"
        else:
            return "poor"

    async def _analyze_material(self, cropped_image: np.ndarray) -> MaterialAnalysis:
        """
        使用传统图像处理方法分析鞋子材质
        
        通过纹理特征、光泽度、表面结构等特征识别材质
        """
        if cropped_image is None:
            return MaterialAnalysis("未知", 0.0)
        
        try:
            # 转换为灰度图
            gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)
            
            # 1. 计算纹理特征 - 使用局部二值模式(LBP)的简化版本
            texture_score = self._calculate_texture_score(gray)
            
            # 2. 计算光泽度/反光度
            gloss_score = self._calculate_gloss_score(cropped_image, gray)
            
            # 3. 计算表面粗糙度
            roughness_score = self._calculate_roughness_score(gray)
            
            # 4. 计算边缘密度（编织纹理）
            weave_score = self._calculate_weave_score(gray)
            
            # 5. 计算光滑度
            smoothness_score = self._calculate_smoothness_score(gray)
            
            # 材质特征映射
            materials = {
                "网面/织物": {
                    "texture": 0.8,      # 高纹理
                    "gloss": 0.2,        # 低光泽
                    "roughness": 0.6,    # 中等粗糙
                    "weave": 0.9,        # 高编织纹理
                    "smoothness": 0.2    # 低光滑度
                },
                "皮革": {
                    "texture": 0.3,      # 低纹理
                    "gloss": 0.7,        # 高光泽
                    "roughness": 0.2,    # 低粗糙
                    "weave": 0.1,        # 低编织纹理
                    "smoothness": 0.8    # 高光滑度
                },
                "合成革/PU": {
                    "texture": 0.2,      # 很低纹理
                    "gloss": 0.8,        # 很高光泽
                    "roughness": 0.1,    # 很低粗糙
                    "weave": 0.0,        # 无编织纹理
                    "smoothness": 0.9    # 很高光滑度
                },
                "帆布": {
                    "texture": 0.9,      # 很高纹理
                    "gloss": 0.1,        # 很低光泽
                    "roughness": 0.7,    # 较高粗糙
                    "weave": 0.95,       # 很高编织纹理
                    "smoothness": 0.1    # 很低光滑度
                },
                "麂皮/绒面": {
                    "texture": 0.7,      # 高纹理
                    "gloss": 0.1,        # 很低光泽（哑光）
                    "roughness": 0.8,    # 高粗糙
                    "weave": 0.3,        # 低编织纹理
                    "smoothness": 0.3    # 低光滑度
                },
                "橡胶": {
                    "texture": 0.1,      # 很低纹理
                    "gloss": 0.4,        # 中等光泽
                    "roughness": 0.3,    # 低粗糙
                    "weave": 0.0,        # 无编织纹理
                    "smoothness": 0.6    # 中等光滑度
                }
            }
            
            # 计算每种材质的匹配度
            material_scores = {}
            for material, features in materials.items():
                # 计算欧氏距离（归一化后的差异）
                diff_texture = abs(texture_score - features["texture"])
                diff_gloss = abs(gloss_score - features["gloss"])
                diff_roughness = abs(roughness_score - features["roughness"])
                diff_weave = abs(weave_score - features["weave"])
                diff_smoothness = abs(smoothness_score - features["smoothness"])
                
                # 总差异越小，匹配度越高
                total_diff = (diff_texture + diff_gloss + diff_roughness + 
                             diff_weave + diff_smoothness) / 5
                match_score = max(0, 1 - total_diff)
                material_scores[material] = match_score
            
            # 排序获取最佳匹配
            sorted_materials = sorted(material_scores.items(), key=lambda x: x[1], reverse=True)
            best_material = sorted_materials[0][0]
            best_confidence = sorted_materials[0][1]
            
            return MaterialAnalysis(
                material=best_material,
                confidence=best_confidence,
                all_materials=dict(sorted_materials)
            )
            
        except Exception as e:
            self.logger.warning(f"材质分析错误: {e}")
            return MaterialAnalysis("未知", 0.0)
    
    def _calculate_texture_score(self, gray: np.ndarray) -> float:
        """计算纹理复杂度分数 (0-1)"""
        # 使用标准差衡量纹理复杂度
        std_dev = np.std(gray)
        # 归一化到0-1范围（假设标准差范围0-80）
        score = min(std_dev / 80.0, 1.0)
        return score
    
    def _calculate_gloss_score(self, image: np.ndarray, gray: np.ndarray) -> float:
        """计算光泽度分数 (0-1)"""
        # 计算高光区域的比例
        # 高光像素：亮度大于200的像素
        bright_pixels = np.sum(gray > 200)
        total_pixels = gray.size
        gloss_ratio = bright_pixels / total_pixels
        
        # 同时考虑色彩饱和度（光泽材质通常饱和度较低）
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        saturation = hsv[:, :, 1]
        avg_saturation = np.mean(saturation) / 255.0
        
        # 综合计算：高光比例高且饱和度低 = 高光泽
        score = gloss_ratio * (1 - avg_saturation * 0.5)
        return min(score * 3, 1.0)  # 放大并限制到0-1
    
    def _calculate_roughness_score(self, gray: np.ndarray) -> float:
        """计算表面粗糙度分数 (0-1)"""
        # 使用拉普拉斯算子检测边缘密度
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        roughness = np.var(laplacian)
        
        # 归一化（假设方差范围0-500）
        score = min(roughness / 500.0, 1.0)
        return score
    
    def _calculate_weave_score(self, gray: np.ndarray) -> float:
        """计算编织纹理分数 (0-1)"""
        # 使用傅里叶变换检测周期性纹理（编织特征）
        f_transform = np.fft.fft2(gray)
        f_shift = np.fft.fftshift(f_transform)
        magnitude = np.abs(f_shift)
        
        # 计算频谱的集中度（编织纹理有特定的频率分布）
        rows, cols = magnitude.shape
        crow, ccol = rows // 2, cols // 2
        
        # 提取中频区域的能量（编织纹理通常在中频）
        mask = np.zeros_like(magnitude)
        r_outer = min(rows, cols) // 4
        r_inner = min(rows, cols) // 8
        
        y, x = np.ogrid[:rows, :cols]
        mask_area = (x - ccol) ** 2 + (y - crow) ** 2
        mask[(mask_area >= r_inner**2) & (mask_area <= r_outer**2)] = 1
        
        weave_energy = np.sum(magnitude * mask) / np.sum(mask)
        total_energy = np.sum(magnitude)
        
        # 编织纹理在中频有较高能量
        score = min(weave_energy / (total_energy / 10 + 1e-10), 1.0)
        return score
    
    def _calculate_smoothness_score(self, gray: np.ndarray) -> float:
        """计算表面光滑度分数 (0-1)"""
        # 使用高斯模糊后的差异来衡量平滑度
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        diff = np.abs(gray.astype(float) - blurred.astype(float))
        smoothness = 1.0 - (np.mean(diff) / 255.0)
        return smoothness
    
    def _encode_image_to_base64(self, image: np.ndarray, max_size: tuple = (1024, 1024), quality: int = 85) -> str:
        """将图片转换为base64编码，并进行压缩"""
        try:
            # 转换BGR到RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_image)
            
            # 如果图片太大，进行缩放
            if pil_image.size[0] > max_size[0] or pil_image.size[1] > max_size[1]:
                pil_image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # 保存到内存
            buffer = io.BytesIO()
            pil_image.save(buffer, format='JPEG', quality=quality)
            buffer.seek(0)
            
            encoded = base64.b64encode(buffer.read()).decode('utf-8')
            return encoded
        except Exception as e:
            self.logger.warning(f"图片压缩失败: {e}，使用原始图片")
            # 降级处理：直接编码原始图片
            _, buffer = cv2.imencode('.jpg', image)
            encoded = base64.b64encode(buffer).decode('utf-8')
            return encoded

    async def generate_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
        """
        调用大模型API生成洗涤和保养建议
        
        Returns:
            {'washing': '洗涤建议', 'care': '保养建议'}
        """
        # 构建prompt
        prompt = self._build_prompt(analysis)
        
        try:
            # 调用豆包API (OpenAI兼容格式)
            if OPENAI_AVAILABLE and hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
                import httpx
                
                # 创建带超时的异步HTTP客户端 (120秒超时)
                http_client = httpx.AsyncClient(
                    timeout=120.0,
                    follow_redirects=True
                )
                
                client = openai.AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=getattr(settings, 'OPENAI_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3'),
                    http_client=http_client
                )
                
                model = getattr(settings, 'OPENAI_MODEL', 'doubao-seed-2-0-lite-260215')
                
                # 准备图片（如果有裁剪后的图片）
                image_content = None
                if analysis.detection.cropped_image is not None:
                    base64_image = self._encode_image_to_base64(analysis.detection.cropped_image)
                    image_content = {
                        "type": "input_image",
                        "image_url": f"data:image/jpeg;base64,{base64_image}"
                    }

                # 构建输入内容
                content = []
                if image_content:
                    content.append(image_content)
                content.append({
                    "type": "input_text",
                    "text": prompt
                })
                
                # 使用豆包Responses API (异步调用)
                response = await client.responses.create(
                    model=model,
                    input=[
                        {
                            "role": "user",
                            "content": content
                        }
                    ]
                )
                
                # 解析响应
                content_text = ""
                if hasattr(response, 'output') and response.output:
                    for item in response.output:
                        if item.type == "message" and hasattr(item, 'content'):
                            for c in item.content:
                                if c.type == "output_text":
                                    content_text = c.text
                                    break
                
                # 解析LLM提取的特征（JSON格式）
                llm_features = self._extract_llm_features(content_text)
                
                # 用LLM识别的特征覆盖本地结果
                if llm_features:
                    self._apply_llm_features(analysis, llm_features)
                
                # 解析建议
                washing = ""
                care = ""
                other_sections = []  # 存储其他章节
                
                # 按Markdown格式解析 - 改进的解析逻辑
                if "###" in content_text:
                    sections = content_text.split("###")
                    for section in sections:
                        section = section.strip()
                        if not section:
                            continue
                        
                        # 获取章节标题（第一行）
                        lines = section.split('\n', 1)
                        title = lines[0].strip() if lines else ""
                        section_content = "### " + section if not section.startswith("#") else "###" + section
                        
                        # 识别洗涤相关部分（标题匹配优先）
                        if any(keyword in title for keyword in ["洗涤", "清洗", "所需工具", "步骤"]):
                            if washing:
                                washing += "\n\n" + section_content
                            else:
                                washing = section_content
                        # 识别保养相关部分
                        elif any(keyword in title for keyword in ["保养", "维护", "存放", "防护"]):
                            if care:
                                care += "\n\n" + section_content
                            else:
                                care = section_content
                        # 其他章节（如注意事项）归入洗涤
                        elif any(keyword in title for keyword in ["注意", "禁止", "警告"]):
                            other_sections.append(section_content)
                
                # 如果没有解析到洗涤部分，但有其他章节（如注意事项），将其作为洗涤内容
                if not washing and other_sections:
                    washing = "\n\n".join(other_sections)
                
                # 如果仍然没有洗涤内容，使用整个内容
                if not washing:
                    washing = content_text if content_text else "请使用温和的清洁剂和软毛刷进行清洗。"
                
                # 如果没有解析到保养部分，使用默认建议（不包含标题，标题由调用方添加）
                if not care:
                    care = """- 日常维护：每次穿着后，及时用干净软布擦去鞋面浮灰和浅层污渍
- 存放防护：长期不穿时，清理干净鞋子后塞入鞋撑维持鞋型，放置在干燥通风处
- 防污预处理：可以在鞋面喷一层专业的运动鞋防水防污喷雾
- 穿着防护：尽量避免在雨天穿着，防止雨水浸泡导致开胶发黄"""
                
                return {
                    'washing': washing.strip(),
                    'care': care.strip(),
                    'llm_features': llm_features  # 返回LLM识别的特征
                }
            else:
                # 如果没有API，返回默认建议
                self.logger.warning("OpenAI API未配置，使用默认建议")
                return self._get_default_recommendations(analysis)
                
        except Exception as e:
            self.logger.error(f"大模型API调用错误: {e}")
            return self._get_default_recommendations(analysis)
        finally:
            # 关闭异步HTTP客户端
            if 'http_client' in locals():
                await http_client.aclose()
    
    def _build_prompt(self, analysis: ShoeAnalysisResult) -> str:
        """构建大模型prompt"""
        colors_str = ", ".join([f"{c[0]}({c[1]*100:.0f}%)" for c in analysis.colors.dominant_colors])
        
        prompt = f"""你是一位专业的鞋子清洗保养专家。请根据提供的鞋子图片和系统识别的信息，重新分析并提取鞋子的特征，然后生成详细的洗涤保养方案。

【系统识别的参考信息（可能不完全准确）】
- 品牌: {analysis.brand.brand} (置信度: {analysis.brand.confidence:.1%})
- 类别: {analysis.category.category} (置信度: {analysis.category.confidence:.1%})
- 材质: {analysis.material.material} (置信度: {analysis.material.confidence:.1%})
- 主要颜色: {analysis.colors.primary_color}
- 颜色分布: {colors_str}
- 脏污程度: {analysis.dirt.dirt_level} (评分: {analysis.dirt.dirt_score:.1%})
- 是否有明显污渍: {'是' if analysis.dirt.has_stains else '否'}

请基于图片重新分析，并在回复开头以JSON格式返回你的识别结果（覆盖系统识别）：

```json
{{
  "brand": "品牌名称",
  "category": "鞋子类型（如：运动鞋/皮鞋/帆布鞋等）",
  "material": "主要材质",
  "primary_color": "主要颜色",
  "secondary_colors": ["次要颜色1", "次要颜色2"],
  "dirt_level": "脏污程度（clean/light/moderate/heavy）",
  "has_stains": true/false,
  "confidence": 0.95
}}
```

然后继续输出洗涤保养方案：

### 洗涤步骤
详细描述清洗这双鞋子的具体步骤

### 所需工具
列出需要的清洁工具

### 注意事项
重要的清洗禁忌和注意事项

### 保养建议
日常保养和存放建议

请确保JSON格式正确，且洗涤方案基于你重新识别的材质和脏污程度。"""
        
        return prompt
    
    def _extract_llm_features(self, content_text: str) -> Optional[Dict[str, Any]]:
        """
        从LLM响应中提取JSON格式的特征数据
        
        Args:
            content_text: LLM的完整响应文本
            
        Returns:
            解析后的特征字典，如果解析失败返回None
        """
        try:
            # 查找JSON代码块
            import re
            json_match = re.search(r'```json\s*(.*?)\s*```', content_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # 尝试查找花括号包裹的JSON
                json_match = re.search(r'\{[\s\S]*"brand"[\s\S]*\}', content_text)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    return None
            
            features = json.loads(json_str)
            self.logger.info(f"LLM识别特征: {features}")
            return features
        except Exception as e:
            self.logger.warning(f"解析LLM特征失败: {e}")
            return None
    
    def _apply_llm_features(self, analysis: ShoeAnalysisResult, llm_features: Dict[str, Any]) -> None:
        """
        用LLM识别的特征覆盖本地模型的结果
        
        Args:
            analysis: 本地分析结果对象
            llm_features: LLM识别的特征字典
        """
        try:
            # 覆盖品牌
            if 'brand' in llm_features and llm_features['brand']:
                old_brand = analysis.brand.brand
                analysis.brand.brand = llm_features['brand']
                analysis.brand.confidence = llm_features.get('confidence', 0.95)
                self.logger.info(f"品牌覆盖: {old_brand} -> {analysis.brand.brand}")
            
            # 覆盖类别
            if 'category' in llm_features and llm_features['category']:
                old_category = analysis.category.category
                analysis.category.category = llm_features['category']
                analysis.category.confidence = llm_features.get('confidence', 0.95)
                self.logger.info(f"类别覆盖: {old_category} -> {analysis.category.category}")
            
            # 覆盖材质
            if 'material' in llm_features and llm_features['material']:
                old_material = analysis.material.material
                analysis.material.material = llm_features['material']
                analysis.material.confidence = llm_features.get('confidence', 0.95)
                self.logger.info(f"材质覆盖: {old_material} -> {analysis.material.material}")
            
            # 覆盖主要颜色
            if 'primary_color' in llm_features and llm_features['primary_color']:
                old_color = analysis.colors.primary_color
                analysis.colors.primary_color = llm_features['primary_color']
                # 更新颜色分布
                if 'secondary_colors' in llm_features:
                    colors = [(llm_features['primary_color'], 0.6)]
                    for color in llm_features['secondary_colors'][:2]:
                        colors.append((color, 0.2))
                    analysis.colors.dominant_colors = colors
                self.logger.info(f"颜色覆盖: {old_color} -> {analysis.colors.primary_color}")
            
            # 覆盖脏污程度
            if 'dirt_level' in llm_features:
                old_dirt = analysis.dirt.dirt_level
                analysis.dirt.dirt_level = llm_features['dirt_level']
                self.logger.info(f"脏污程度覆盖: {old_dirt} -> {analysis.dirt.dirt_level}")
            
            # 覆盖污渍检测
            if 'has_stains' in llm_features:
                analysis.dirt.has_stains = llm_features['has_stains']
            
            self.logger.info("LLM特征已成功应用到分析结果")
        except Exception as e:
            self.logger.error(f"应用LLM特征失败: {e}")
    
    def _get_default_recommendations(self, analysis: ShoeAnalysisResult) -> Dict[str, str]:
        """获取默认建议（当API不可用时）"""
        category = analysis.category.category
        dirt_level = analysis.dirt.dirt_level
        brand = analysis.brand.brand
        color = analysis.colors.primary_color
        
        dirt_level_map = {
            'clean': '干净',
            'light': '轻微脏污',
            'moderate': '中度脏污',
            'medium': '中度脏污',
            'heavy': '重度脏污',
        }
        dirt_level_cn = dirt_level_map.get(dirt_level, '未知')
        
        washing = f"""### 所需工具
- 软毛刷
- 中性洗涤剂
- 干净毛巾
- 水盆

### 洗涤步骤

#### 步骤1：预处理
用干软毛刷轻轻刷去表面灰尘和浮土。

#### 步骤2：配置清洁液
中性洗涤剂与温水按1:10比例稀释。

#### 步骤3：清洁鞋面
用软毛刷蘸取清洁液，轻轻刷洗鞋面。

#### 步骤4：擦拭晾干
用干净毛巾擦去多余水分，置于阴凉通风处自然晾干。

### 注意事项
- 避免使用含漂白成分的洗涤剂
- 不要直接暴晒
- 避免机洗"""
        
        care = f"""- 定期清洁保养，延长使用寿命
- 存放时放入鞋撑保持形状
- 避免长时间暴晒
- 保持干燥通风
- 轮换穿着，避免连续多日穿同一双"""
        
        return {
            'washing': washing,
            'care': care
        }


# 全局服务实例
_shoe_analysis_service: Optional[ShoeAnalysisService] = None


def get_shoe_analysis_service() -> ShoeAnalysisService:
    """获取鞋子分析服务实例（单例）"""
    global _shoe_analysis_service
    if _shoe_analysis_service is None:
        _shoe_analysis_service = ShoeAnalysisService()
    return _shoe_analysis_service
