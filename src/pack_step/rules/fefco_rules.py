from dataclasses import dataclass

from pack_step.domain.models import FEFCO_NAMES, WrappingMedium
from pack_step.features.engineering import ProductFeatures
from pack_step.rules.inner_dim_rules import InnerDimensionRecommendation


@dataclass(frozen=True)
class FefcoRecommendation:
    code: str
    name: str
    efficiency_score: float


def _volume_mm3(length: float, width: float, height: float) -> float:
    return length * width * height


def compute_efficiency_score(
    product_features: ProductFeatures,
    inner: InnerDimensionRecommendation,
    fefco_code: str,
) -> float:
    product_vol = _volume_mm3(
        product_features.length_mm,
        product_features.width_mm,
        product_features.height_mm,
    )
    box_vol = _volume_mm3(inner.length_mm, inner.width_mm, inner.height_mm)
    if product_vol <= 0:
        return 0.0

    waste_ratio = (box_vol - product_vol) / product_vol
    waste_penalty = min(waste_ratio / 2.0, 1.0)

    length_width_ratio = inner.length_mm / inner.width_mm if inner.width_mm > 0 else 1.0
    style_bonus = {
        "0201": 0.05,
        "0203": 0.0,
        "0301": 0.02,
        "0401": 0.0,
        "0427": 0.03,
        "0215": -0.02,
    }.get(fefco_code, 0.0)

    non_standard_penalty = 0.05 if length_width_ratio > 2.5 else 0.0
    score = 1.0 - waste_penalty - non_standard_penalty + style_bonus
    return max(0.0, min(1.0, score))


def recommend_fefco_style(
    features: ProductFeatures,
    inner: InnerDimensionRecommendation,
    medium: WrappingMedium,
) -> FefcoRecommendation:
    longest_side = max(inner.length_mm, inner.width_mm, inner.height_mm)
    length_width_ratio = inner.length_mm / inner.width_mm if inner.width_mm > 0 else 1.0
    box_aspect = inner.height_mm / inner.width_mm if inner.width_mm > 0 else 0.0

    if longest_side < 300:
        code = "0427"
    elif box_aspect < 0.3:
        code = "0301"
    elif length_width_ratio > 2.0 or features.weight_kg > 12.0:
        code = "0203"
    elif features.aspect_ratio < 0.4 and inner.width_mm > inner.height_mm:
        code = "0401"
    elif medium == WrappingMedium.FLUTE_MEDIUM and features.fragility_proxy > 0.6:
        code = "0215"
    else:
        code = "0201"

    efficiency = compute_efficiency_score(features, inner, code)
    return FefcoRecommendation(
        code=code,
        name=FEFCO_NAMES[code],
        efficiency_score=round(efficiency, 4),
    )
