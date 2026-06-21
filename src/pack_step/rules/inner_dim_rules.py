from dataclasses import dataclass

from pack_step.domain.models import FLUTE_THICKNESS_MM, MATERIAL_THICKNESS_MM, WrappingMedium
from pack_step.features.engineering import ProductFeatures
from pack_step.rules.flute_rules import FluteRecommendation


@dataclass(frozen=True)
class InnerDimensionRecommendation:
    length_mm: float
    width_mm: float
    height_mm: float
    clearance_mm: float


TOP_PADDING_MM = 10.0
BASE_CLEARANCE_MM = 5.0


def _material_thickness(medium: WrappingMedium, flute: FluteRecommendation | None) -> float:
    if medium == WrappingMedium.FLUTE_MEDIUM and flute is not None:
        return FLUTE_THICKNESS_MM[flute.flute_type.value]
    return MATERIAL_THICKNESS_MM[medium.value]


def recommend_inner_dimensions(
    features: ProductFeatures,
    medium: WrappingMedium,
    rounds: int,
    flute: FluteRecommendation | None = None,
) -> InnerDimensionRecommendation:
    thickness = _material_thickness(medium, flute)
    clearance = BASE_CLEARANCE_MM + rounds * thickness

    return InnerDimensionRecommendation(
        length_mm=features.length_mm + 2 * clearance,
        width_mm=features.width_mm + 2 * clearance,
        height_mm=features.height_mm + 2 * clearance + TOP_PADDING_MM,
        clearance_mm=clearance,
    )
