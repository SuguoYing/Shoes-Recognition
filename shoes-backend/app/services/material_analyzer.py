import logging
import numpy as np
import cv2
from app.services.models import MaterialAnalysis

logger = logging.getLogger(__name__)

MATERIAL_FEATURES = {
    "网面/织物": {
        "texture": 0.8, "gloss": 0.2, "roughness": 0.6,
        "weave": 0.9, "smoothness": 0.2, "color_uniformity": 0.3, "edge_density": 0.8
    },
    "皮革": {
        "texture": 0.3, "gloss": 0.7, "roughness": 0.2,
        "weave": 0.1, "smoothness": 0.8, "color_uniformity": 0.8, "edge_density": 0.2
    },
    "合成革/PU": {
        "texture": 0.2, "gloss": 0.8, "roughness": 0.1,
        "weave": 0.0, "smoothness": 0.9, "color_uniformity": 0.9, "edge_density": 0.1
    },
    "帆布": {
        "texture": 0.9, "gloss": 0.1, "roughness": 0.7,
        "weave": 0.95, "smoothness": 0.1, "color_uniformity": 0.4, "edge_density": 0.7
    },
    "麂皮/绒面": {
        "texture": 0.7, "gloss": 0.1, "roughness": 0.8,
        "weave": 0.3, "smoothness": 0.3, "color_uniformity": 0.5, "edge_density": 0.4
    },
    "橡胶": {
        "texture": 0.1, "gloss": 0.4, "roughness": 0.3,
        "weave": 0.0, "smoothness": 0.6, "color_uniformity": 0.7, "edge_density": 0.1
    }
}

FEATURE_WEIGHTS = {
    "texture": 0.15, "gloss": 0.20, "roughness": 0.15,
    "weave": 0.20, "smoothness": 0.10, "color_uniformity": 0.10, "edge_density": 0.10
}


class MaterialAnalyzer:
    def analyze(self, cropped_image: np.ndarray) -> MaterialAnalysis:
        if cropped_image is None:
            return MaterialAnalysis("未知", 0.0)

        try:
            gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)

            measured = {
                "texture": _calculate_texture_score(gray),
                "gloss": _calculate_gloss_score(cropped_image, gray),
                "roughness": _calculate_roughness_score(gray),
                "weave": _calculate_weave_score(gray),
                "smoothness": _calculate_smoothness_score(gray),
                "color_uniformity": _calculate_color_uniformity(hsv),
                "edge_density": _calculate_edge_density(gray)
            }

            material_scores = {}
            for material, features in MATERIAL_FEATURES.items():
                weighted_diff = 0.0
                for key, weight in FEATURE_WEIGHTS.items():
                    diff = abs(measured.get(key, 0.5) - features.get(key, 0.5))
                    weighted_diff += diff * weight
                match_score = max(0, 1 - weighted_diff)
                material_scores[material] = match_score

            sorted_materials = sorted(material_scores.items(), key=lambda x: x[1], reverse=True)
            best_material = sorted_materials[0][0]
            best_confidence = sorted_materials[0][1]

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
    std_dev = np.std(gray)
    score = min(std_dev / 80.0, 1.0)
    return score


def _calculate_gloss_score(image: np.ndarray, gray: np.ndarray) -> float:
    bright_pixels = np.sum(gray > 200)
    total_pixels = gray.size
    gloss_ratio = bright_pixels / total_pixels

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation = hsv[:, :, 1]
    avg_saturation = np.mean(saturation) / 255.0

    score = gloss_ratio * (1 - avg_saturation * 0.5)
    return min(score * 3, 1.0)


def _calculate_roughness_score(gray: np.ndarray) -> float:
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    roughness = np.var(laplacian)
    score = min(roughness / 500.0, 1.0)
    return score


def _calculate_weave_score(gray: np.ndarray) -> float:
    f_transform = np.fft.fft2(gray)
    f_shift = np.fft.fftshift(f_transform)
    magnitude = np.abs(f_shift)

    rows, cols = magnitude.shape
    crow, ccol = rows // 2, cols // 2

    mask = np.zeros_like(magnitude)
    r_outer = min(rows, cols) // 4
    r_inner = min(rows, cols) // 8

    y, x = np.ogrid[:rows, :cols]
    mask_area = (x - ccol) ** 2 + (y - crow) ** 2
    mask[(mask_area >= r_inner ** 2) & (mask_area <= r_outer ** 2)] = 1

    weave_energy = np.sum(magnitude * mask) / np.sum(mask)
    total_energy = np.sum(magnitude)

    score = min(weave_energy / (total_energy / 10 + 1e-10), 1.0)
    return score


def _calculate_smoothness_score(gray: np.ndarray) -> float:
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    diff = np.abs(gray.astype(float) - blurred.astype(float))
    smoothness = 1.0 - (np.mean(diff) / 255.0)
    return smoothness


def _calculate_color_uniformity(hsv: np.ndarray) -> float:
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    h_std = np.std(h) / 180.0
    s_std = np.std(s) / 255.0
    uniformity = 1.0 - (h_std * 0.4 + s_std * 0.6)
    return max(0.0, min(1.0, uniformity))


def _calculate_edge_density(gray: np.ndarray) -> float:
    edges = cv2.Canny(gray, 50, 150)
    edge_pixels = np.sum(edges > 0)
    total_pixels = edges.size
    density = edge_pixels / total_pixels
    return min(density * 5.0, 1.0)
