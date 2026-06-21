from dataclasses import dataclass

from pack_step.domain.models import FluteType
from pack_step.features.engineering import ProductFeatures, round_to_standard_gsm


@dataclass(frozen=True)
class FluteRecommendation:
    flute_type: FluteType
    outer_liner_gsm: int
    medium_gsm: int
    inner_liner_gsm: int


FLUTE_GRAMMAGE_RANGES: dict[FluteType, tuple[tuple[int, int], int, tuple[int, int]]] = {
    FluteType.E: ((90, 120), 90, (90, 120)),
    FluteType.B: ((110, 140), 110, (110, 140)),
    FluteType.C: ((125, 175), 120, (125, 175)),
    FluteType.A: ((150, 200), 150, (150, 200)),
}


def _scale_gsm(base_min: int, base_max: int, features: ProductFeatures) -> int:
    span = base_max - base_min
    factor = min(features.weight_kg / 20.0 + features.density_kg_m3 / 1000.0, 1.0)
    raw = base_min + span * factor
    return round_to_standard_gsm(raw)


def recommend_flute_type(features: ProductFeatures) -> FluteType:
    if (
        features.material_fragility >= 0.85
        or features.weight_kg > 12.0
        or (features.density_kg_m3 > 800 and features.fragility_proxy > 0.5)
    ):
        return FluteType.A
    if (
        5.0 < features.weight_kg <= 12.0
        or features.material_fragility >= 0.55
        or (features.aspect_ratio > 1.2 and features.weight_kg > 3.0)
    ):
        return FluteType.C
    if 1.5 < features.weight_kg <= 5.0 or (
        features.density_kg_m3 <= 300 and features.weight_kg > 1.0
    ):
        return FluteType.B
    return FluteType.E


def recommend_flute_spec(features: ProductFeatures) -> FluteRecommendation:
    flute_type = recommend_flute_type(features)
    outer_range, medium_base, inner_range = FLUTE_GRAMMAGE_RANGES[flute_type]
    outer = _scale_gsm(outer_range[0], outer_range[1], features)
    medium = round_to_standard_gsm(medium_base + features.weight_kg * 2)
    inner = _scale_gsm(inner_range[0], inner_range[1], features)
    return FluteRecommendation(
        flute_type=flute_type,
        outer_liner_gsm=outer,
        medium_gsm=medium,
        inner_liner_gsm=inner,
    )
