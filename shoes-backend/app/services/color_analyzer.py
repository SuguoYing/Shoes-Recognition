import logging
import numpy as np
import cv2
from collections import Counter
from app.services.models import ColorAnalysis

logger = logging.getLogger(__name__)

COLOR_TABLE = [
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0, "v_max": 0.15, "name": "黑色"},
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.85, "v_max": 1.0, "name": "白色"},
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.15, "v_max": 0.35, "name": "深灰色"},
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.35, "v_max": 0.65, "name": "灰色"},
    {"h_min": 0, "h_max": 180, "s_min": 0, "s_max": 0.12, "v_min": 0.65, "v_max": 0.85, "name": "浅灰色"},
    {"h_min": 170, "h_max": 180, "s_min": 0.12, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.12, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深红色"},
    {"h_min": 170, "h_max": 180, "s_min": 0.6, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.6, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "红色"},
    {"h_min": 170, "h_max": 180, "s_min": 0.12, "s_max": 0.6, "v_min": 0.4, "v_max": 1.0, "name": "浅红色"},
    {"h_min": 0, "h_max": 10, "s_min": 0.12, "s_max": 0.6, "v_min": 0.4, "v_max": 1.0, "name": "浅红色"},
    {"h_min": 10, "h_max": 25, "s_min": 0.6, "s_max": 1.0, "v_min": 0, "v_max": 0.5, "name": "棕色"},
    {"h_min": 10, "h_max": 25, "s_min": 0.5, "s_max": 1.0, "v_min": 0.5, "v_max": 1.0, "name": "橙红色"},
    {"h_min": 10, "h_max": 25, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 1.0, "name": "浅棕色"},
    {"h_min": 25, "h_max": 40, "s_min": 0.6, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "橙色"},
    {"h_min": 25, "h_max": 40, "s_min": 0.12, "s_max": 0.6, "v_min": 0, "v_max": 1.0, "name": "浅橙色"},
    {"h_min": 40, "h_max": 55, "s_min": 0.5, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "黄色"},
    {"h_min": 40, "h_max": 55, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 1.0, "name": "米色"},
    {"h_min": 55, "h_max": 80, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "黄绿色"},
    {"h_min": 55, "h_max": 80, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅绿色"},
    {"h_min": 80, "h_max": 100, "s_min": 0.4, "s_max": 1.0, "v_min": 0.4, "v_max": 1.0, "name": "绿色"},
    {"h_min": 80, "h_max": 100, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 0.4, "name": "深绿色"},
    {"h_min": 80, "h_max": 100, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅绿色"},
    {"h_min": 100, "h_max": 140, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "青色"},
    {"h_min": 100, "h_max": 140, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅青色"},
    {"h_min": 140, "h_max": 165, "s_min": 0.5, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "蓝色"},
    {"h_min": 140, "h_max": 165, "s_min": 0.12, "s_max": 0.5, "v_min": 0, "v_max": 0.4, "name": "深蓝色"},
    {"h_min": 140, "h_max": 165, "s_min": 0.12, "s_max": 0.5, "v_min": 0.4, "v_max": 1.0, "name": "浅蓝色"},
    {"h_min": 165, "h_max": 170, "s_min": 0.4, "s_max": 1.0, "v_min": 0, "v_max": 1.0, "name": "紫色"},
    {"h_min": 165, "h_max": 170, "s_min": 0.12, "s_max": 0.4, "v_min": 0, "v_max": 1.0, "name": "浅紫色"},
]


class ColorAnalyzer:
    def analyze(self, cropped_image: np.ndarray) -> ColorAnalysis:
        if cropped_image is None:
            return ColorAnalysis([], "未知", [])

        try:
            rgb_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2RGB)
            hsv_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)

            pixels_rgb = rgb_image.reshape(-1, 3)
            pixels_hsv = hsv_image.reshape(-1, 3)

            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=6, random_state=42, n_init=10)
            kmeans.fit(pixels_rgb)

            colors = kmeans.cluster_centers_.astype(int)
            labels = kmeans.labels_

            color_counts = Counter(labels)
            total_pixels = len(labels)

            dominant_colors = []
            for i, color_rgb in enumerate(colors):
                ratio = color_counts[i] / total_pixels
                if ratio < 0.02:
                    continue

                avg_hsv = pixels_hsv[labels == i].mean(axis=0)
                color_name = get_color_name_hsv(color_rgb, avg_hsv)
                dominant_colors.append((color_name, ratio))

            dominant_colors.sort(key=lambda x: x[1], reverse=True)

            merged_colors = merge_same_name_colors(dominant_colors)

            return ColorAnalysis(
                dominant_colors=merged_colors[:3],
                primary_color=merged_colors[0][0] if merged_colors else "未知",
                color_palette=[tuple(c) for c in colors]
            )

        except Exception as e:
            logger.error(f"颜色分析错误: {e}")
            return ColorAnalysis([], "未知", [])


def get_color_name_hsv(rgb: np.ndarray, avg_hsv: np.ndarray) -> str:
    h, s, v = avg_hsv[0], avg_hsv[1] / 255.0, avg_hsv[2] / 255.0

    for rule in COLOR_TABLE:
        h_match = (h >= rule["h_min"] and h < rule["h_max"]) or \
                  (rule["h_min"] > rule["h_max"] and (h >= rule["h_min"] or h < rule["h_max"]))
        if h_match and rule["s_min"] <= s < rule["s_max"] and rule["v_min"] <= v < rule["v_max"]:
            return rule["name"]

    return "灰色"


def merge_same_name_colors(colors: list) -> list:
    merged = {}
    for name, ratio in colors:
        if name in merged:
            merged[name] += ratio
        else:
            merged[name] = ratio
    result = sorted(merged.items(), key=lambda x: x[1], reverse=True)
    return result
