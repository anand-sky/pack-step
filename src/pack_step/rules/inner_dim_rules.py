from dataclasses import dataclass

from pack_step.domain.models import FLUTE_THICKNESS_MM, WrappingMedium
from pack_step.features.engineering import ProductFeatures
from pack_step.rules.flute_rules import FluteRecommendation
from pack_step.rules.wrapping_spec_rules import (
    material_thickness_from_gsm,
    material_thickness_from_microns,
)


@dataclass(frozen=True)
class InnerDimensionRecommendation:
    length_mm: float
    width_mm: float
    height_mm: float
    clearance_mm: float


TOP_PADDING_MM = 10.0
BASE_CLEARANCE_MM = 5.0


def _material_thickness(
    medium: WrappingMedium,
    flute: FluteRecommendation | None,
    paper_gsm: int | None = None,
    film_microns: int | None = None,
) -> float:
    if medium == WrappingMedium.FLUTE_MEDIUM and flute is not None:
        return FLUTE_THICKNESS_MM[flute.flute_type.value]
    if medium == WrappingMedium.PAPER and paper_gsm is not None:
        return material_thickness_from_gsm(paper_gsm)
    if medium == WrappingMedium.PLASTIC_FILM and film_microns is not None:
        return material_thickness_from_microns(film_microns)
    from pack_step.domain.models import MATERIAL_THICKNESS_MM

    return MATERIAL_THICKNESS_MM[medium.value]


def recommend_inner_dimensions(
    features: ProductFeatures,
    medium: WrappingMedium,
    rounds: int,
    flute: FluteRecommendation | None = None,
    paper_gsm: int | None = None,
    film_microns: int | None = None,
) -> InnerDimensionRecommendation:
    thickness = _material_thickness(medium, flute, paper_gsm, film_microns)
    clearance = BASE_CLEARANCE_MM + rounds * thickness

    return InnerDimensionRecommendation(
        length_mm=features.length_mm + 2 * clearance,
        width_mm=features.width_mm + 2 * clearance,
        height_mm=features.height_mm + 2 * clearance + TOP_PADDING_MM,
        clearance_mm=clearance,
    )
