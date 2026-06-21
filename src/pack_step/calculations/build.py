from pack_step.domain.calculations import (
    DerivedFeaturesCalculation,
    FefcoCalculation,
    FluteSpecCalculation,
    InnerDimensionsCalculation,
    StepCalculations,
    WeightSummaryCalculation,
    WrappingMediumCalculation,
    WrappingRoundsCalculation,
    WrappingWeightCalculation,
)
from pack_step.domain.models import (
    FEFCO_NAMES,
    FLUTE_THICKNESS_MM,
    FluteSpec,
    InnerDimensions,
    ProductInput,
    WrappingMedium,
)
from pack_step.features.engineering import ProductFeatures
from pack_step.rules.inner_dim_rules import BASE_CLEARANCE_MM, TOP_PADDING_MM, recommend_inner_dimensions
from pack_step.rules.flute_rules import FluteRecommendation
from pack_step.rules.wrapping_spec_rules import (
    material_thickness_from_gsm,
    material_thickness_from_microns,
)


def _wrap_surface_area_m2(features: ProductFeatures) -> float:
    l_mm = features.length_mm
    w_mm = features.width_mm
    h_mm = features.height_mm
    surface_mm2 = 2.0 * (l_mm * w_mm + l_mm * h_mm + w_mm * h_mm)
    return (surface_mm2 / 1_000_000.0) * features.shape_surface_factor


def _material_thickness_mm(
    medium: WrappingMedium,
    flute: FluteSpec | None,
    paper_gsm: int | None,
    film_microns: int | None,
) -> float:
    if medium == WrappingMedium.FLUTE_MEDIUM and flute is not None:
        return FLUTE_THICKNESS_MM[flute.flute_type.value]
    if medium == WrappingMedium.PAPER and paper_gsm is not None:
        return material_thickness_from_gsm(paper_gsm)
    if medium == WrappingMedium.PLASTIC_FILM and film_microns is not None:
        return material_thickness_from_microns(film_microns)
    from pack_step.domain.models import MATERIAL_THICKNESS_MM

    return MATERIAL_THICKNESS_MM[medium.value]


def _effective_gsm(
    medium: WrappingMedium,
    flute: FluteSpec | None,
    paper_gsm: int | None,
    film_microns: int | None,
) -> tuple[float, float]:
    if medium == WrappingMedium.FLUTE_MEDIUM and flute is not None:
        total = flute.outer_liner_gsm + flute.medium_gsm + flute.inner_liner_gsm
        return float(total), float(total) / 3.0
    if medium == WrappingMedium.PAPER and paper_gsm is not None:
        return float(paper_gsm), float(paper_gsm)
    if medium == WrappingMedium.PLASTIC_FILM and film_microns is not None:
        # Approximate film density ~0.92 g/cm³ → gsm ≈ microns × 0.92
        gsm = film_microns * 0.92
        return gsm, gsm
    return 90.0, 90.0


def _flute_to_rule_spec(flute: FluteSpec) -> FluteRecommendation:
    from pack_step.domain.models import FluteType

    return FluteRecommendation(
        flute_type=FluteType(flute.flute_type.value),
        outer_liner_gsm=flute.outer_liner_gsm,
        medium_gsm=flute.medium_gsm,
        inner_liner_gsm=flute.inner_liner_gsm,
    )


def build_step_calculations(
    product: ProductInput,
    features: ProductFeatures,
    medium: WrappingMedium,
    wrapping_conf: float,
    flute: FluteSpec | None,
    flute_conf: float | None,
    rounds: int,
    rounds_conf: float,
    inner: InnerDimensions,
    inner_conf: float,
    fefco_code: str,
    fefco_conf: float,
    efficiency_score: float,
    paper_gsm: int | None = None,
    film_thickness_microns: int | None = None,
) -> StepCalculations:
    derived = DerivedFeaturesCalculation(
        length_mm=features.length_mm,
        width_mm=features.width_mm,
        height_mm=features.height_mm,
        volume_m3=features.volume_m3,
        density_kg_m3=features.density_kg_m3,
        perimeter_m=features.perimeter_m,
        aspect_ratio=features.aspect_ratio,
        fragility_proxy=features.fragility_proxy,
        product_material=features.product_material.value,
        product_shape=features.product_shape.value,
        material_fragility=features.material_fragility,
    )

    flute_rule = _flute_to_rule_spec(flute) if flute else None
    rule_inner = recommend_inner_dimensions(
        features, medium, rounds, flute_rule, paper_gsm, film_thickness_microns
    )
    thickness = _material_thickness_mm(medium, flute, paper_gsm, film_thickness_microns)
    clearance = rule_inner.clearance_mm

    surface_m2 = _wrap_surface_area_m2(features)
    effective_gsm, gsm_per_layer = _effective_gsm(
        medium, flute, paper_gsm, film_thickness_microns
    )
    wrapping_weight_kg = (surface_m2 * effective_gsm * rounds) / 1000.0
    total_packed = product.weight_kg + wrapping_weight_kg
    increase_pct = (
        (wrapping_weight_kg / product.weight_kg) * 100.0 if product.weight_kg > 0 else 0.0
    )

    product_vol = features.volume_m3
    inner_vol_m3 = (
        inner.length_mm * inner.width_mm * inner.height_mm
    ) / 1_000_000_000.0
    waste_ratio = (inner_vol_m3 - product_vol) / product_vol if product_vol > 0 else 0.0

    flute_calc = None
    if flute is not None and flute_conf is not None:
        flute_calc = FluteSpecCalculation(
            flute_type=flute.flute_type.value,
            outer_liner_gsm=flute.outer_liner_gsm,
            medium_gsm=flute.medium_gsm,
            inner_liner_gsm=flute.inner_liner_gsm,
            total_board_gsm=flute.outer_liner_gsm + flute.medium_gsm + flute.inner_liner_gsm,
            flute_thickness_mm=FLUTE_THICKNESS_MM[flute.flute_type.value],
            confidence=flute_conf,
        )

    return StepCalculations(
        derived_features=derived,
        wrapping_medium=WrappingMediumCalculation(medium=medium, confidence=wrapping_conf),
        flute_spec=flute_calc,
        wrapping_rounds=WrappingRoundsCalculation(rounds=rounds, confidence=rounds_conf),
        wrapping_weight=WrappingWeightCalculation(
            wrap_surface_area_m2=round(surface_m2, 6),
            effective_gsm=effective_gsm,
            gsm_per_layer=round(gsm_per_layer, 2),
            paper_gsm=paper_gsm,
            film_thickness_microns=film_thickness_microns,
            rounds=rounds,
            wrapping_weight_kg=round(wrapping_weight_kg, 4),
            weight_increase_kg=round(wrapping_weight_kg, 4),
        ),
        inner_dimensions=InnerDimensionsCalculation(
            base_clearance_mm=BASE_CLEARANCE_MM,
            material_thickness_mm_per_layer=thickness,
            rounds=rounds,
            clearance_per_side_mm=round(clearance, 3),
            top_padding_mm=TOP_PADDING_MM,
            product_length_mm=features.length_mm,
            product_width_mm=features.width_mm,
            product_height_mm=features.height_mm,
            rule_inner_length_mm=rule_inner.length_mm,
            rule_inner_width_mm=rule_inner.width_mm,
            rule_inner_height_mm=rule_inner.height_mm,
            predicted_inner_length_mm=inner.length_mm,
            predicted_inner_width_mm=inner.width_mm,
            predicted_inner_height_mm=inner.height_mm,
            length_increase_mm=inner.length_mm - features.length_mm,
            width_increase_mm=inner.width_mm - features.width_mm,
            height_increase_mm=inner.height_mm - features.height_mm,
            confidence=inner_conf,
        ),
        weight_summary=WeightSummaryCalculation(
            product_weight_kg=product.weight_kg,
            wrapping_weight_kg=round(wrapping_weight_kg, 4),
            total_packed_weight_kg=round(total_packed, 4),
            weight_increase_percent=round(increase_pct, 2),
        ),
        fefco=FefcoCalculation(
            code=fefco_code,
            name=FEFCO_NAMES.get(fefco_code, fefco_code),
            product_volume_m3=round(product_vol, 6),
            inner_box_volume_m3=round(inner_vol_m3, 6),
            volume_waste_ratio=round(waste_ratio, 4),
            efficiency_score=efficiency_score,
            confidence=fefco_conf,
        ),
    )
