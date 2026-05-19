import logging
import numpy as np
import cv2
from app.services.models import DirtAnalysis

logger = logging.getLogger(__name__)


class DirtAnalyzer:
    def analyze(self, cropped_image: np.ndarray) -> DirtAnalysis:
        if cropped_image is None:
            return DirtAnalysis("clean", 0.0, [], False)

        try:
            hsv = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)
            gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)

            h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

            brown_mask = ((h >= 8) & (h <= 30) & (s >= 40) & (v >= 40) & (v <= 200)).astype(np.uint8) * 255
            dark_mask = ((v < 80) & (s < 60)).astype(np.uint8) * 255
            yellow_stain_mask = ((h >= 20) & (h <= 35) & (s >= 40) & (v >= 100) & (v <= 220)).astype(np.uint8) * 255

            dirt_mask = cv2.bitwise_or(brown_mask, dark_mask)
            dirt_mask = cv2.bitwise_or(dirt_mask, yellow_stain_mask)

            kernel_small = np.ones((3, 3), np.uint8)
            kernel_large = np.ones((7, 7), np.uint8)
            dirt_mask = cv2.morphologyEx(dirt_mask, cv2.MORPH_OPEN, kernel_small)
            dirt_mask = cv2.morphologyEx(dirt_mask, cv2.MORPH_CLOSE, kernel_large)

            dirt_pixels = np.sum(dirt_mask > 0)
            total_pixels = dirt_mask.size
            dirt_ratio = dirt_pixels / total_pixels

            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Laplacian(blurred, cv2.CV_64F)
            edge_variance = np.var(edges)
            edge_dirt_score = min(edge_variance / 2000.0, 1.0)

            local_mean = cv2.blur(gray.astype(float), (15, 15))
            local_var = cv2.filter2D((gray.astype(float) - local_mean) ** 2, -1, np.ones((15, 15)) / 225.0)
            unevenness = np.mean(local_var > 400)

            combined_score = dirt_ratio * 0.5 + edge_dirt_score * 0.25 + unevenness * 0.25

            if combined_score < 0.05:
                dirt_level = "clean"
            elif combined_score < 0.15:
                dirt_level = "light"
            elif combined_score < 0.30:
                dirt_level = "moderate"
            else:
                dirt_level = "heavy"

            contours, _ = cv2.findContours(dirt_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            dirt_areas = []
            img_area = cropped_image.shape[0] * cropped_image.shape[1]

            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area > img_area * 0.001:
                    x, y, w, h = cv2.boundingRect(cnt)
                    dirt_areas.append({
                        'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h),
                        'area': float(area)
                    })

            dirt_areas.sort(key=lambda a: a['area'], reverse=True)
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
        if dirt.dirt_level == "clean":
            return "excellent"
        elif dirt.dirt_level == "light":
            return "good"
        elif dirt.dirt_level == "moderate":
            return "fair"
        else:
            return "poor"
