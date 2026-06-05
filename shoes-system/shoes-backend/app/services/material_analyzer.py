"""
材质分析模块

本模块实现了鞋子材质的识别功能，采用 7 维特征向量模板匹配算法。

核心算法:
    1. 提取图像的 7 维特征向量:
        - texture: 纹理度（灰度标准差）
        - gloss: 光泽度（高亮像素占比 × (1 - 饱和度×0.5)）
        - roughness: 粗糙度（Laplacian 方差）
        - weave: 编织度（FFT 中频环形区域能量比）
        - smoothness: 平滑度（1 - 与高斯模糊的差异均值）
        - color_uniformity: 颜色均匀度（1 - HSV 标准差加权和）
        - edge_density: 边缘密度（Canny 边缘像素占比）
    
    2. 与预定义的材质模板进行加权距离匹配:
        match_score = max(0, 1 - Σ weight_i × |measured_i - template_i|)
    
    3. 选择匹配分数最高的材质作为识别结果

支持的材质类型:
    - 网面/织物: 高纹理度、高编织度、低光泽度
    - 皮革: 高光泽度、高平滑度、低编织度
    - 合成革/PU: 最高光泽度、最高平滑度、无编织
    - 帆布: 最高纹理度、最高编织度、低光泽度
    - 麂皮/绒面: 高纹理度、高粗糙度、低光泽度
    - 橡胶: 低纹理度、中等光泽度、无编织

主要组件:
    - MATERIAL_FEATURES: 材质特征模板字典
    - FEATURE_WEIGHTS: 特征权重字典
    - MaterialAnalyzer: 材质分析器类
"""

import logging
import numpy as np
import cv2
from app.services.models import MaterialAnalysis

logger = logging.getLogger(__name__)

# 材质特征模板
# 每种材质定义了 7 个特征维度的典型值
# 这些值基于经验和对不同材质的观察总结
MATERIAL_FEATURES = {
    "网面/织物": {
        "texture": 0.8,           # 高纹理度（网眼结构）
        "gloss": 0.2,             # 低光泽度（哑光）
        "roughness": 0.6,         # 中高粗糙度
        "weave": 0.9,             # 高编织度（明显的编织纹理）
        "smoothness": 0.2,        # 低平滑度
        "color_uniformity": 0.3,  # 低颜色均匀度（多色交织）
        "edge_density": 0.8       # 高边缘密度（网眼边界）
    },
    "皮革": {
        "texture": 0.3,           # 中低纹理度
        "gloss": 0.7,             # 高光泽度（天然皮革光泽）
        "roughness": 0.2,         # 低粗糙度（相对平滑）
        "weave": 0.1,             # 低编织度（无编织纹理）
        "smoothness": 0.8,        # 高平滑度
        "color_uniformity": 0.8,  # 高颜色均匀度
        "edge_density": 0.2       # 低边缘密度
    },
    "合成革/PU": {
        "texture": 0.2,           # 低纹理度（人造材料更均匀）
        "gloss": 0.8,             # 高光泽度（PU 涂层）
        "roughness": 0.1,         # 低粗糙度（非常平滑）
        "weave": 0.0,             # 无编织度
        "smoothness": 0.9,        # 高平滑度
        "color_uniformity": 0.9,  # 高颜色均匀度
        "edge_density": 0.1       # 低边缘密度
    },
    "帆布": {
        "texture": 0.9,           # 高纹理度（粗糙表面）
        "gloss": 0.1,             # 低光泽度（哑光）
        "roughness": 0.7,         # 高粗糙度
        "weave": 0.95,            # 最高编织度（明显编织纹理）
        "smoothness": 0.1,        # 低平滑度
        "color_uniformity": 0.4,  # 中低颜色均匀度
        "edge_density": 0.7       # 高边缘密度
    },
    "麂皮/绒面": {
        "texture": 0.7,           # 高纹理度（绒毛结构）
        "gloss": 0.1,             # 低光泽度（哑光）
        "roughness": 0.8,         # 高粗糙度（绒毛触感）
        "weave": 0.3,             # 低编织度
        "smoothness": 0.3,        # 低平滑度
        "color_uniformity": 0.5,  # 中等颜色均匀度
        "edge_density": 0.4       # 中等边缘密度
    },
    "橡胶": {
        "texture": 0.1,           # 低纹理度（均匀表面）
        "gloss": 0.4,             # 中等光泽度
        "roughness": 0.3,         # 中低粗糙度
        "weave": 0.0,             # 无编织度
        "smoothness": 0.6,        # 中高平滑度
        "color_uniformity": 0.7,  # 中高颜色均匀度
        "edge_density": 0.1       # 低边缘密度
    }
}

# 特征权重
# 不同特征对材质识别的重要程度不同
FEATURE_WEIGHTS = {
    "texture": 0.15,           # 纹理度权重
    "gloss": 0.20,             # 光泽度权重（最重要）
    "roughness": 0.15,         # 粗糙度权重
    "weave": 0.20,             # 编织度权重（最重要）
    "smoothness": 0.10,        # 平滑度权重
    "color_uniformity": 0.10,  # 颜色均匀度权重
    "edge_density": 0.10       # 边缘密度权重
}


class MaterialAnalyzer:
    """
    材质分析器类
    
    使用 7 维特征向量模板匹配算法识别鞋子材质。
    
    方法:
        analyze: 分析图像材质，返回 MaterialAnalysis 对象
    """
    
    def analyze(self, cropped_image: np.ndarray) -> MaterialAnalysis:
        """
        分析图像的材质类型
        
        算法流程:
            1. 颜色空间转换 (BGR → Gray, BGR → HSV)
            2. 提取 7 维特征向量
            3. 与每种材质模板计算加权距离
            4. 选择匹配分数最高的材质
            5. 如果最高分数 < 0.3，标记为 "混合材质"
        
        参数:
            cropped_image: 裁剪后的鞋子图像 (BGR 格式的 numpy 数组)
        
        返回:
            MaterialAnalysis 对象，包含:
                - material: 材质名称
                - confidence: 匹配置信度 [0, 1]
                - all_materials: 所有材质的匹配分数字典
        
        示例:
            analyzer = MaterialAnalyzer()
            result = analyzer.analyze(shoe_image)
            print(result.material)  # 输出: "网面/织物"
            print(result.confidence)  # 输出: 0.78
        """
        if cropped_image is None:
            return MaterialAnalysis("未知", 0.0)

        try:
            # ==================== 步骤 1: 颜色空间转换 ====================
            gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)

            # ==================== 步骤 2: 提取 7 维特征向量 ====================
            measured = {
                "texture": _calculate_texture_score(gray),
                "gloss": _calculate_gloss_score(cropped_image, gray),
                "roughness": _calculate_roughness_score(gray),
                "weave": _calculate_weave_score(gray),
                "smoothness": _calculate_smoothness_score(gray),
                "color_uniformity": _calculate_color_uniformity(hsv),
                "edge_density": _calculate_edge_density(gray)
            }

            # ==================== 步骤 3: 与材质模板匹配 ====================
            material_scores = {}
            for material, features in MATERIAL_FEATURES.items():
                # 计算加权距离
                weighted_diff = 0.0
                for key, weight in FEATURE_WEIGHTS.items():
                    # 计算特征差异的绝对值
                    diff = abs(measured.get(key, 0.5) - features.get(key, 0.5))
                    # 加权累加
                    weighted_diff += diff * weight
                
                # 匹配分数 = 1 - 加权距离（越大越好）
                match_score = max(0, 1 - weighted_diff)
                material_scores[material] = match_score

            # ==================== 步骤 4: 选择最佳匹配 ====================
            sorted_materials = sorted(material_scores.items(), key=lambda x: x[1], reverse=True)
            best_material = sorted_materials[0][0]
            best_confidence = sorted_materials[0][1]

            # ==================== 步骤 5: 置信度阈值判断 ====================
            # 如果最高分数 < 0.3，认为是混合材质
            if best_confidence < 0.3:
                best_material = "混合材质"

            return MaterialAnalysis(
                material=best_material,
                confidence=best_confidence,
                all_materials=dict(sorted_materials)
            )

        except Exception as e:
            logger.warning(f"材质分析错误: {e}")
            return MaterialAnalysis("未知", 0.0)


def _calculate_texture_score(gray: np.ndarray) -> float:
    """
    计算纹理度评分
    
    使用灰度图像的标准差来衡量纹理复杂度。
    标准差越大，说明灰度变化越剧烈，纹理越丰富。
    
    参数:
        gray: 灰度图像
    
    返回:
        纹理度评分 [0, 1]
    
    公式:
        score = min(std_dev / 80.0, 1.0)
    """
    std_dev = np.std(gray)
    score = min(std_dev / 80.0, 1.0)
    return score


def _calculate_gloss_score(image: np.ndarray, gray: np.ndarray) -> float:
    """
    计算光泽度评分
    
    光泽度由两部分决定:
        1. 高亮像素占比（灰度值 > 200 的像素）
        2. 平均饱和度的反向影响（饱和度越低，光泽感越强）
    
    参数:
        image: BGR 图像
        gray: 灰度图像
    
    返回:
        光泽度评分 [0, 1]
    
    公式:
        gloss_ratio = count(gray > 200) / total_pixels
        avg_saturation = mean(S_channel) / 255
        score = min(gloss_ratio × (1 - avg_saturation × 0.5) × 3, 1.0)
    """
    # 计算高亮像素占比
    bright_pixels = np.sum(gray > 200)
    total_pixels = gray.size
    gloss_ratio = bright_pixels / total_pixels

    # 计算平均饱和度
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation = hsv[:, :, 1]
    avg_saturation = np.mean(saturation) / 255.0

    # 光泽度 = 高亮占比 × (1 - 饱和度×0.5)
    # 饱和度越低，光泽感越强（如白色高光）
    score = gloss_ratio * (1 - avg_saturation * 0.5)
    return min(score * 3, 1.0)


def _calculate_roughness_score(gray: np.ndarray) -> float:
    """
    计算粗糙度评分
    
    使用 Laplacian 算子的方差来衡量表面粗糙度。
    Laplacian 检测二阶导数变化，方差越大说明表面越粗糙。
    
    参数:
        gray: 灰度图像
    
    返回:
        粗糙度评分 [0, 1]
    
    公式:
        laplacian = Laplacian(gray)
        roughness = Var(laplacian)
        score = min(roughness / 500.0, 1.0)
    """
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    roughness = np.var(laplacian)
    score = min(roughness / 500.0, 1.0)
    return score


def _calculate_weave_score(gray: np.ndarray) -> float:
    """
    计算编织度评分
    
    使用二维傅里叶变换（FFT）分析图像的频域特征。
    编织纹理（如网眼、布纹）会在频域中产生特定的中频能量分布。
    
    参数:
        gray: 灰度图像
    
    返回:
        编织度评分 [0, 1]
    
    算法:
        1. 对图像进行 2D FFT
        2. 将零频分量移到中心
        3. 计算中频环形区域（r_inner 到 r_outer）的能量
        4. 归一化能量比作为编织度评分
    
    公式:
        F = FFT2(gray)
        F_shift = FFTShift(F)
        magnitude = |F_shift|
        mask = 环形区域掩膜 (r_inner ≤ r ≤ r_outer)
        weave_energy = Σ(magnitude × mask) / Σ(mask)
        score = min(weave_energy / (total_energy / 10), 1.0)
    """
    # 二维傅里叶变换
    f_transform = np.fft.fft2(gray)
    # 将零频分量移到中心
    f_shift = np.fft.fftshift(f_transform)
    # 计算幅度谱
    magnitude = np.abs(f_shift)

    # 定义中频环形区域
    rows, cols = magnitude.shape
    crow, ccol = rows // 2, cols // 2  # 中心点

    # 创建环形掩膜
    mask = np.zeros_like(magnitude)
    r_outer = min(rows, cols) // 4   # 外半径
    r_inner = min(rows, cols) // 8   # 内半径

    # 使用网格计算距离
    y, x = np.ogrid[:rows, :cols]
    mask_area = (x - ccol) ** 2 + (y - crow) ** 2
    # 选择中频环形区域
    mask[(mask_area >= r_inner ** 2) & (mask_area <= r_outer ** 2)] = 1

    # 计算中频能量
    weave_energy = np.sum(magnitude * mask) / np.sum(mask)
    total_energy = np.sum(magnitude)

    # 归一化
    score = min(weave_energy / (total_energy / 10 + 1e-10), 1.0)
    return score


def _calculate_smoothness_score(gray: np.ndarray) -> float:
    """
    计算平滑度评分
    
    通过比较原图与高斯模糊后的图像来衡量平滑度。
    如果图像本身很平滑，模糊后变化不大；反之变化较大。
    
    参数:
        gray: 灰度图像
    
    返回:
        平滑度评分 [0, 1]
    
    公式:
        blurred = GaussianBlur(gray, (5, 5))
        diff = |gray - blurred|
        smoothness = 1 - mean(diff) / 255
    """
    # 高斯模糊
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    # 计算差异
    diff = np.abs(gray.astype(float) - blurred.astype(float))
    # 平滑度 = 1 - 归一化差异均值
    smoothness = 1.0 - (np.mean(diff) / 255.0)
    return smoothness


def _calculate_color_uniformity(hsv: np.ndarray) -> float:
    """
    计算颜色均匀度评分
    
    使用 HSV 颜色空间的 H 和 S 通道标准差来衡量颜色均匀度。
    标准差越小，颜色越均匀。
    
    参数:
        hsv: HSV 颜色图像
    
    返回:
        颜色均匀度评分 [0, 1]
    
    公式:
        h_std = Std(H) / 180
        s_std = Std(S) / 255
        uniformity = 1 - (h_std × 0.4 + s_std × 0.6)
    
    注意:
        H 通道权重较低（0.4），因为色调变化可能由材质本身特性引起
        S 通道权重较高（0.6），饱和度变化更能反映颜色均匀性
    """
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    # 归一化标准差
    h_std = np.std(h) / 180.0
    s_std = np.std(s) / 255.0
    # 均匀度 = 1 - 加权标准差
    uniformity = 1.0 - (h_std * 0.4 + s_std * 0.6)
    return max(0.0, min(1.0, uniformity))


def _calculate_edge_density(gray: np.ndarray) -> float:
    """
    计算边缘密度评分
    
    使用 Canny 边缘检测器检测图像边缘，计算边缘像素占比。
    边缘密度高说明纹理复杂（如网眼、编织纹理）。
    
    参数:
        gray: 灰度图像
    
    返回:
        边缘密度评分 [0, 1]
    
    公式:
        edges = Canny(gray, 50, 150)
        density = count(edges > 0) / total_pixels
        score = min(density × 5.0, 1.0)
    """
    # Canny 边缘检测
    edges = cv2.Canny(gray, 50, 150)
    # 计算边缘像素占比
    edge_pixels = np.sum(edges > 0)
    total_pixels = edges.size
    density = edge_pixels / total_pixels
    # 归一化（× 5 放大）
    return min(density * 5.0, 1.0)
