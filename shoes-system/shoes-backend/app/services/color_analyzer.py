"""
颜色分析模块

本模块实现了鞋子颜色分析功能，使用 KMeans 聚类算法提取主要颜色，
并通过 HSV 颜色空间的查找表将颜色映射为中文颜色名称。

核心算法流程:
    1. 将图像从 BGR 转换为 RGB 和 HSV 颜色空间
    2. 使用 KMeans 算法对像素进行聚类（默认 6 个聚类中心）
    3. 计算每个聚类中心的占比，过滤掉占比过小的颜色
    4. 使用 HSV 查找表将聚类中心映射为中文颜色名称
    5. 合并同名颜色，返回主要颜色列表

主要组件:
    - COLOR_TABLE: HSV 颜色查找表，定义了 30 种颜色的 HSV 区间
    - ColorAnalyzer: 颜色分析器类
    - get_color_name_hsv: HSV 到颜色名称的映射函数
    - merge_same_name_colors: 合并同名颜色的函数
"""

import logging
import numpy as np
import cv2
from collections import Counter
from app.services.models import ColorAnalysis

logger = logging.getLogger(__name__)

# HSV 颜色查找表
# 定义了各种颜色在 HSV 颜色空间中的区间范围
# H: 色调 (0-180), S: 饱和度 (0-1), V: 明度 (0-1)
# 注意: OpenCV 中 H 范围是 0-180，S 和 V 范围是 0-255
COLOR_TABLE = [
    # ==================== 无彩色系（低饱和度） ====================
    # 黑色: 低饱和度 + 低明度
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0, "v_max": 0.15, "name": "黑色"},
    # 白色: 低饱和度 + 高明度
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.85, "v_max": 1.0, "name": "白色"},
    # 深灰色: 低饱和度 + 较低明度
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.15, "v_max": 0.35, "name": "深灰色"},
    # 灰色: 低饱和度 + 中等明度
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.35, "v_max": 0.65, "name": "灰色"},
    # 浅灰色: 低饱和度 + 较高明度
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.65, "v_max": 0.85, "name": "浅灰色"},
    
    # ==================== 红色系 (H: 0-10 或 170-180) ====================
    # 深红色: 高饱和度 + 低明度
    {"h_min": 170, "h_max": 180, "s_min": 0.12, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.12, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深红色"},
    # 红色: 高饱和度 + 中高明度
    {"h_min": 170, "h_max": 180, "s_min": 0.6, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.6, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "红色"},
    # 浅红色: 中等饱和度 + 中高明度
    {"h_min": 170, "h_max": 180, "s_min": 0.12, "s_max": 0.6, "v_min": 0.4, "v_max": 1.0, "name": "浅红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.12, "s_max": 0.6, "v_min": 0.4, "v_max": 1.0, "name": "浅红色"},
    
    # ==================== 棕色/橙色系 (H: 10-40) ====================
    # 棕色: 高饱和度 + 低明度
    {"h_min": 10, "h_max": 25, "s_min": 0.6, "s_max": 1.0, "v_min": 0, "v_max": 0.5, "name": "棕色"},
    # 橙红色: 高饱和度 + 高明度
    {"h_min": 10, "h_max": 25, "s_min": 0.5, "s_max": 1.0, "v_min": 0.5, "v_max": 1.0, "name": "橙红色"},
    # 浅棕色: 中等饱和度
    {"h_min": 10, "h_max": 25, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 1.0, "name": "浅棕色"},
    # 橙色: H 在 25-40 之间
    {"h_min": 25, "h_max": 40, "s_min": 0.6, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "橙色"},
    {"h_min": 25, "h_max": 40, "s_min": 0.12, "s_max": 0.6, "v_min": 0, "v_max": 1.0, "name": "浅橙色"},
    
    # ==================== 黄色系 (H: 40-55) ====================
    {"h_min": 40, "h_max": 55, "s_min": 0.5, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "黄色"},
    {"h_min": 40, "h_max": 55, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 1.0, "name": "米色"},
    
    # ==================== 绿色系 (H: 55-100) ====================
    # 黄绿色: H 在 55-80 之间
    {"h_min": 55, "h_max": 80, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "黄绿色"},
    {"h_min": 55, "h_max": 80, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅绿色"},
    # 绿色: H 在 80-100 之间
    {"h_min": 80, "h_max": 100, "s_min": 0.4, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "绿色"},
    {"h_min": 80, "h_max": 100, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深绿色"},
    {"h_min": 80, "h_max": 100, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅绿色"},
    
    # ==================== 青色系 (H: 100-140) ====================
    {"h_min": 100, "h_max": 140, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "青色"},
    {"h_min": 100, "h_max": 140, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅青色"},
    
    # ==================== 蓝色系 (H: 140-165) ====================
    {"h_min": 140, "h_max": 165, "s_min": 0.5, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "蓝色"},
    {"h_min": 140, "h_max": 165, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 0.4, "name": "深蓝色"},
    {"h_min": 140, "h_max": 165, "s_min": 0.12, "s_max": 0.5, "v_min": 0.4, "v_max": 1.0, "name": "浅蓝色"},
    
    # ==================== 紫色系 (H: 165-170) ====================
    {"h_min": 165, "h_max": 170, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "紫色"},
    {"h_min": 165, "h_max": 170, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅紫色"},
]


class ColorAnalyzer:
    """
    颜色分析器类
    
    使用 KMeans 聚类算法分析图像中的主要颜色，
    并通过 HSV 颜色查找表将颜色映射为中文颜色名称。
    
    方法:
        analyze: 分析图像颜色，返回 ColorAnalysis 对象
    """
    
    def analyze(self, cropped_image: np.ndarray) -> ColorAnalysis:
        """
        分析图像中的主要颜色
        
        算法流程:
            1. 将图像转换为 RGB 和 HSV 颜色空间
            2. 使用 KMeans 对像素进行聚类（6 个聚类中心）
            3. 计算每个聚类中心的占比，过滤占比 < 2% 的颜色
            4. 使用 HSV 查找表将聚类中心映射为颜色名称
            5. 合并同名颜色，按占比降序排序
        
        参数:
            cropped_image: 裁剪后的鞋子图像 (BGR 格式的 numpy 数组)
        
        返回:
            ColorAnalysis 对象，包含:
                - dominant_colors: 主要颜色列表 [(颜色名, 占比), ...]
                - primary_color: 主要颜色名称
                - color_palette: 颜色调色板 (RGB 值列表)
        
        示例:
            analyzer = ColorAnalyzer()
            result = analyzer.analyze(shoe_image)
            print(result.primary_color)  # 输出: "白色"
            print(result.dominant_colors)  # 输出: [("白色", 0.45), ("黑色", 0.35)]
        """
        if cropped_image is None:
            return ColorAnalysis([], "未知", [])

        try:
            # 步骤 1: 颜色空间转换
            # 将 BGR 图像转换为 RGB（用于 KMeans 聚类）
            rgb_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2RGB)
            # 将 BGR 图像转换为 HSV（用于颜色命名）
            hsv_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)

            # 步骤 2: 将图像展平为像素矩阵
            # 每行代表一个像素，每列代表一个颜色通道
            pixels_rgb = rgb_image.reshape(-1, 3)
            pixels_hsv = hsv_image.reshape(-1, 3)

            # 步骤 3: KMeans 聚类
            # 使用 6 个聚类中心来提取主要颜色
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=6, random_state=42, n_init=10)
            kmeans.fit(pixels_rgb)

            # 获取聚类中心（RGB 值）和每个像素的簇标签
            colors = kmeans.cluster_centers_.astype(int)
            labels = kmeans.labels_

            # 步骤 4: 计算每个聚类中心的占比
            color_counts = Counter(labels)
            total_pixels = len(labels)

            dominant_colors = []
            for i, color_rgb in enumerate(colors):
                # 计算该聚类中心的像素占比
                ratio = color_counts[i] / total_pixels
                
                # 过滤掉占比过小的颜色（< 2%）
                if ratio < 0.02:
                    continue

                # 步骤 5: 计算该聚类中心的平均 HSV 值
                # 用于后续的颜色命名
                avg_hsv = pixels_hsv[labels == i].mean(axis=0)
                
                # 步骤 6: 使用 HSV 查找表获取颜色名称
                color_name = get_color_name_hsv(color_rgb, avg_hsv)
                dominant_colors.append((color_name, ratio))

            # 步骤 7: 按占比降序排序
            dominant_colors.sort(key=lambda x: x[1], reverse=True)

            # 步骤 8: 合并同名颜色
            # 例如: 多个聚类中心可能都被识别为 "白色"，需要合并它们的占比
            merged_colors = merge_same_name_colors(dominant_colors)

            # 步骤 9: 返回颜色分析结果
            return ColorAnalysis(
                dominant_colors=merged_colors[:3],  # 只保留前 3 种主要颜色
                primary_color=merged_colors[0][0] if merged_colors else "未知",
                color_palette=[tuple(c) for c in colors]  # 保存调色板用于可视化
            )

        except Exception as e:
            logger.error(f"颜色分析错误: {e}")
            return ColorAnalysis([], "未知", [])


def get_color_name_hsv(rgb: np.ndarray, avg_hsv: np.ndarray) -> str:
    """
    根据 HSV 值获取颜色名称
    
    使用预定义的 HSV 颜色查找表，将 HSV 值映射为中文颜色名称。
    查找表定义了 30 种颜色的 HSV 区间范围。
    
    参数:
        rgb: RGB 颜色值（未使用，保留用于扩展）
        avg_hsv: 平均 HSV 值，格式为 [H, S, V]
                H: 0-180 (OpenCV 范围)
                S: 0-255
                V: 0-255
    
    返回:
        中文颜色名称字符串，如 "红色"、"深蓝色"、"白色" 等
        如果没有匹配的规则，返回 "灰色"
    
    算法:
        遍历 COLOR_TABLE 中的每条规则，检查 HSV 是否在规则定义的区间内。
        规则匹配条件:
            - H 在 [h_min, h_max) 范围内（支持跨越 0 度的红色区间）
            - S 在 [s_min, s_max) 范围内
            - V 在 [v_min, v_max) 范围内
    
    示例:
        >>> hsv = np.array([0, 200, 200])  # 红色
        >>> get_color_name_hsv(rgb, hsv)
        '红色'
    """
    # 将 HSV 值归一化到 [0, 1] 范围
    h, s, v = avg_hsv[0], avg_hsv[1] / 255.0, avg_hsv[2] / 255.0

    # 遍历颜色查找表
    for rule in COLOR_TABLE:
        # 检查 H 是否在规则范围内
        # 注意: 红色的 H 范围跨越 0 度（170-180 和 0-10），需要特殊处理
        h_match = (h >= rule["h_min"] and h < rule["h_max"]) or \
                  (rule["h_min"] > rule["h_max"] and (h >= rule["h_min"] or h < rule["h_max"]))
        
        # 检查 S 和 V 是否在规则范围内
        if h_match and rule["s_min"] <= s < rule["s_max"] and rule["v_min"] <= v < rule["v_max"]:
            return rule["name"]

    # 如果没有匹配的规则，返回默认值 "灰色"
    return "灰色"


def merge_same_name_colors(colors: list) -> list:
    """
    合并同名颜色
    
    由于 KMeans 聚类可能产生多个被识别为同一颜色的聚类中心，
    需要将同名颜色的占比相加。
    
    参数:
        colors: 颜色列表，格式为 [(颜色名称, 占比), ...]
               例如: [("白色", 0.3), ("白色", 0.15), ("黑色", 0.4)]
    
    返回:
        合并后的颜色列表，按占比降序排序
        例如: [("白色", 0.45), ("黑色", 0.4)]
    
    示例:
        >>> colors = [("白色", 0.3), ("白色", 0.15), ("黑色", 0.4)]
        >>> merge_same_name_colors(colors)
        [('白色', 0.45), ('黑色', 0.4)]
    """
    merged = {}
    for name, ratio in colors:
        if name in merged:
            merged[name] += ratio  # 同名颜色占比相加
        else:
            merged[name] = ratio
    
    # 按占比降序排序
    result = sorted(merged.items(), key=lambda x: x[1], reverse=True)
    return result
