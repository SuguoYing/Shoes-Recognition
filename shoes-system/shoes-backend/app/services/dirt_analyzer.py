"""
脏污分析模块

本模块实现了鞋子脏污程度的分析功能，采用多维度融合评分算法。

核心算法:
    使用三个维度的特征融合计算综合脏污评分:
        1. 颜色掩膜脏污占比 (权重 0.5)
           - 检测棕色污渍、暗色污渍、黄色污渍
           - 使用形态学运算去噪和填充
        2. 边缘纹理方差评分 (权重 0.25)
           - 使用 Laplacian 算子检测纹理变化
           - 脏污区域通常有更复杂的纹理
        3. 局部灰度不均匀度 (权重 0.25)
           - 计算局部窗口内的灰度方差
           - 污渍区域灰度变化更剧烈

脏污等级划分:
    - clean:    score < 0.05      (干净)
    - light:    0.05 ≤ score < 0.15 (轻微脏污)
    - moderate: 0.15 ≤ score < 0.30 (中度脏污)
    - heavy:    score ≥ 0.30      (重度脏污)

主要组件:
    - DirtAnalyzer: 脏污分析器类
"""

import logging
import numpy as np
import cv2
from app.services.models import DirtAnalysis

logger = logging.getLogger(__name__)


class DirtAnalyzer:
    """
    脏污分析器类
    
    使用多维度融合算法分析鞋子图像的脏污程度。
    
    方法:
        analyze: 分析图像脏污程度，返回 DirtAnalysis 对象
        assess_condition: 根据脏污等级评估鞋子成色
    """
    
    def analyze(self, cropped_image: np.ndarray) -> DirtAnalysis:
        """
        分析图像的脏污程度
        
        算法流程:
            1. 颜色空间转换 (BGR → HSV, BGR → Gray)
            2. 构建脏污掩膜 (棕色 + 暗色 + 黄色污渍)
            3. 形态学处理 (开运算去噪 + 闭运算填充)
            4. 计算三维评分并融合
            5. 根据融合评分划分脏污等级
            6. 定位污渍区域 (轮廓检测)
        
        参数:
            cropped_image: 裁剪后的鞋子图像 (BGR 格式的 numpy 数组)
        
        返回:
            DirtAnalysis 对象，包含:
                - dirt_level: 脏污等级 ("clean"/"light"/"moderate"/"heavy")
                - dirt_score: 综合脏污评分 [0, 1]
                - dirt_areas: 污渍区域列表 (最多 5 个)
                - has_stains: 是否存在明显污渍
        
        示例:
            analyzer = DirtAnalyzer()
            result = analyzer.analyze(shoe_image)
            print(result.dirt_level)  # 输出: "moderate"
            print(result.dirt_score)  # 输出: 0.22
        """
        if cropped_image is None:
            return DirtAnalysis("clean", 0.0, [], False)

        try:
            # ==================== 步骤 1: 颜色空间转换 ====================
            # HSV 颜色空间用于颜色过滤
            hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)
            # 灰度图像用于纹理分析
            gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)

            # 提取 HSV 三个通道
            h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

            # ==================== 步骤 2: 构建脏污掩膜 ====================
            # 棕色污渍: H 在 8-30 之间，中等饱和度和明度
            # 典型特征: 泥土、泥巴等
            brown_mask = ((h >= 8) & (h <= 30) & (s >= 40) & (v >= 40) & (v <= 200)).astype(np.uint8) * 255
            
            # 暗色污渍: 低明度 + 低饱和度
            # 典型特征: 油污、黑印等
            dark_mask = ((v < 80) & (s < 60)).astype(np.uint8) * 255
            
            # 黄色污渍: H 在 20-35 之间，较高明度
            # 典型特征: 汗渍、老化发黄等
            yellow_stain_mask = ((h >= 20) & (h <= 35) & (s >= 40) & (v >= 100) & (v <= 220)).astype(np.uint8) * 255

            # 合并三种污渍掩膜
            dirt_mask = cv2.bitwise_or(brown_mask, dark_mask)
            dirt_mask = cv2.bitwise_or(dirt_mask, yellow_stain_mask)

            # ==================== 步骤 3: 形态学处理 ====================
            # 开运算 (先腐蚀后膨胀): 去除小的噪点
            kernel_small = np.ones((3, 3), np.uint8)
            # 闭运算 (先膨胀后腐蚀): 填充小的空洞
            kernel_large = np.ones((7, 7), np.uint8)
            
            dirt_mask = cv2.morphologyEx(dirt_mask, cv2.MORPH_OPEN, kernel_small)
            dirt_mask = cv2.morphologyEx(dirt_mask, cv2.MORPH_CLOSE, kernel_large)

            # ==================== 步骤 4: 计算三维评分 ====================
            
            # 维度 1: 脏污掩膜像素占比 (权重 0.5)
            # 计算被标记为脏污的像素占总像素的比例
            dirt_pixels = np.sum(dirt_mask > 0)
            total_pixels = dirt_mask.size
            dirt_ratio = dirt_pixels / total_pixels

            # 维度 2: 边缘纹理方差评分 (权重 0.25)
            # 脏污区域通常有更复杂的纹理，Laplacian 方差更大
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)  # 先高斯模糊去噪
            edges = cv2.Laplacian(blurred, cv2.CV_64F)   # Laplacian 边缘检测
            edge_variance = np.var(edges)                # 计算方差
            edge_dirt_score = min(edge_variance / 2000.0, 1.0)  # 归一化到 [0, 1]

            # 维度 3: 局部灰度不均匀度 (权重 0.25)
            # 计算每个 15×15 窗口内的灰度方差，统计方差较大的区域占比
            local_mean = cv2.blur(gray.astype(float), (15, 15))  # 局部均值
            # 局部方差 = E[X^2] - E[X]^2
            local_var = cv2.filter2D((gray.astype(float) - local_mean) ** 2, -1, np.ones((15, 15)) / 225.0)
            unevenness = np.mean(local_var > 400)  # 方差 > 400 认为是不均匀区域

            # ==================== 步骤 5: 融合评分 ====================
            # 综合评分 = 0.5 × 掩膜占比 + 0.25 × 边缘方差 + 0.25 × 不均匀度
            combined_score = dirt_ratio * 0.5 + edge_dirt_score * 0.25 + unevenness * 0.25

            # ==================== 步骤 6: 划分脏污等级 ====================
            if combined_score < 0.05:
                dirt_level = "clean"      # 干净
            elif combined_score < 0.15:
                dirt_level = "light"      # 轻微脏污
            elif combined_score < 0.30:
                dirt_level = "moderate"   # 中度脏污
            else:
                dirt_level = "heavy"      # 重度脏污

            # ==================== 步骤 7: 定位污渍区域 ====================
            # 使用轮廓检测定位具体的污渍位置
            contours, _ = cv2.findContours(dirt_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            dirt_areas = []
            img_area = cropped_image.shape[0] * cropped_image.shape[1]

            for cnt in contours:
                area = cv2.contourArea(cnt)
                # 过滤掉过小的区域 (面积 < 图片面积的 0.1%)
                if area > img_area * 0.001:
                    x, y, w, h = cv2.boundingRect(cnt)
                    dirt_areas.append({
                        'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h),
                        'area': float(area)
                    })

            # 按面积降序排序，只保留前 5 个最大的污渍区域
            dirt_areas.sort(key=lambda a: a['area'], reverse=True)
            
            # 判断是否存在明显污渍
            has_stains = len(dirt_areas) > 0 or combined_score > 0.1

            return DirtAnalysis(
                dirt_level=dirt_level,
                dirt_score=float(combined_score),
                dirt_areas=dirt_areas[:5],
                has_stains=has_stains
            )

        except Exception as e:
            logger.error(f"脏污分析错误: {e}")
            return DirtAnalysis("clean", 0.0, [], False)

    @staticmethod
    def assess_condition(dirt: DirtAnalysis) -> str:
        """
        根据脏污等级评估鞋子成色
        
        将脏污等级映射为鞋子成色状态，用于快速评估鞋子的整体状况。
        
        参数:
            dirt: DirtAnalysis 对象
        
        返回:
            成色状态字符串:
                - "excellent": 优秀 (干净)
                - "good": 良好 (轻微脏污)
                - "fair": 一般 (中度脏污)
                - "poor": 较差 (重度脏污)
        
        示例:
            >>> condition = DirtAnalyzer.assess_condition(dirt_analysis)
            >>> print(condition)  # 输出: "good"
        """
        if dirt.dirt_level == "clean":
            return "excellent"
        elif dirt.dirt_level == "light":
            return "good"
        elif dirt.dirt_level == "moderate":
            return "fair"
        else:
            return "poor"
