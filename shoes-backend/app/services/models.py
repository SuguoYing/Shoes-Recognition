from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
import numpy as np


@dataclass
class ShoeDetection:
    bbox: Dict[str, float]
    confidence: float
    cropped_image: Optional[np.ndarray] = None


@dataclass
class BrandDetection:
    brand: str
    confidence: float
    all_brands: Dict[str, float] = field(default_factory=dict)


@dataclass
class CategoryDetection:
    category: str
    confidence: float
    all_categories: Dict[str, float] = field(default_factory=dict)


@dataclass
class ColorAnalysis:
    dominant_colors: List[Tuple[str, float]]
    primary_color: str
    color_palette: List[Tuple[int, int, int]]


@dataclass
class DirtAnalysis:
    dirt_level: str
    dirt_score: float
    dirt_areas: List[Dict[str, Any]]
    has_stains: bool


@dataclass
class MaterialAnalysis:
    material: str
    confidence: float
    all_materials: Dict[str, float] = field(default_factory=dict)


@dataclass
class ShoeAnalysisResult:
    detection: ShoeDetection
    brand: BrandDetection
    category: CategoryDetection
    colors: ColorAnalysis
    dirt: DirtAnalysis
    material: MaterialAnalysis
    condition: str = "unknown"
    washing_recommendation: Optional[str] = None
    care_recommendation: Optional[str] = None
