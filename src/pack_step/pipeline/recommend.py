from dataclasses import dataclass

from pack_step.calculations.build import build_step_calculations
from pack_step.domain.models import (
    FEFCO_NAMES,
    FefcoStyle,
    FluteSpec,
    FluteType,
    InnerDimensions,
    PackagingOption,
    PackagingOptionsResponse,
    PackagingRecommendation,
    ProductInput,
    StepConfidence,
    WrappingChoice,
    WrappingMedium,
)
from pack_step.features.engineering import ProductFeatures, engineer_features
from pack_step.inference.model_loader import ModelRegistry, get_registry
from pack_step.inference.steps.fefco import predict_fefco_style
from pack_step.inference.steps.inner_dims import predict_inner_dimensions
from pack_step.rules.fefco_rules import compute_efficiency_score
from pack_step.rules.flute_rules import recommend_flute_spec
from pack_step.rules.inner_dim_rules import InnerDimensionRecommendation
from pack_step.rules.rounds_rules import recommend_wrapping_rounds
from pack_step.rules.wrapping_spec_rules import recommend_film_microns, recommend_paper_gsm


@dataclass(frozen=True)
class PipelineState:
    features: ProductFeatures
    medium: WrappingMedium
    wrapping_conf: float
    flute_spec: FluteSpec | None
    flute_conf: float | None
    paper_gsm: int | None
    film_thickness_microns: int | None
    rounds: int
    rounds_conf: float
    inner: InnerDimensions
    inner_conf: float
    fefco: FefcoStyle


def _flute_spec_from_rules(features: ProductFeatures) -> FluteSpec:
    spec = recommend_flute_spec(features)
    return FluteSpec(
        flute_type=FluteType(spec.flute_type.value),
        outer_liner_gsm=spec.outer_liner_gsm,
        medium_gsm=spec.medium_gsm,
        inner_liner_gsm=spec.inner_liner_gsm,
    )


def _resolve_wrapping_spec(
    product: ProductInput,
    features: ProductFeatures,
) -> tuple[
    WrappingMedium,
    float,
    FluteSpec | None,
    float | None,
    int | None,
    int | None,
]:
    medium = product.wrapping_material
    flute_spec: FluteSpec | None = None
    flute_conf: float | None = None
    paper_gsm: int | None = None
    film_microns: int | None = None

    if medium == WrappingMedium.PAPER:
        paper_gsm = recommend_paper_gsm(features)
    elif medium == WrappingMedium.PLASTIC_FILM:
        film_microns = recommend_film_microns(features)
    else:
        flute_spec = _flute_spec_from_rules(features)
        flute_conf = 1.0

    return medium, 1.0, flute_spec, flute_conf, paper_gsm, film_microns


def _build_recommendation(
    product: ProductInput,
    state: PipelineState,
    fefco: FefcoStyle,
) -> PackagingRecommendation:
    wrapping = WrappingChoice(
        medium=state.medium,
        rounds=state.rounds,
        flute=state.flute_spec,
        paper_gsm=state.paper_gsm,
        film_thickness_microns=state.film_thickness_microns,
        confidence=state.wrapping_conf,
    )
    calculations = build_step_calculations(
        product=product,
        features=state.features,
        medium=state.medium,
        wrapping_conf=state.wrapping_conf,
        flute=state.flute_spec,
        flute_conf=state.flute_conf,
        rounds=state.rounds,
        rounds_conf=state.rounds_conf,
        inner=state.inner,
        inner_conf=state.inner_conf,
        fefco_code=fefco.code,
        fefco_conf=fefco.confidence,
        efficiency_score=fefco.efficiency_score,
        paper_gsm=state.paper_gsm,
        film_thickness_microns=state.film_thickness_microns,
    )
    return PackagingRecommendation(
        inputs=product,
        calculations=calculations,
        wrapping=wrapping,
        inner_dimensions=state.inner,
        fefco=fefco,
        confidence=StepConfidence(
            wrapping=state.wrapping_conf,
            flute=state.flute_conf,
            rounds=state.rounds_conf,
            inner_dimensions=state.inner_conf,
            fefco=fefco.confidence,
        ),
    )


def _run_pipeline(
    product: ProductInput,
    registry: ModelRegistry,
    use_rules_fallback: bool,
) -> PipelineState:
    features = engineer_features(product)
    medium, wrapping_conf, flute_spec, flute_conf, paper_gsm, film_microns = (
        _resolve_wrapping_spec(product, features)
    )

    flute_rule = None
    if flute_spec is not None:
        from pack_step.rules.flute_rules import FluteRecommendation

        flute_rule = FluteRecommendation(
            flute_type=FluteType(flute_spec.flute_type.value),
            outer_liner_gsm=flute_spec.outer_liner_gsm,
            medium_gsm=flute_spec.medium_gsm,
            inner_liner_gsm=flute_spec.inner_liner_gsm,
        )

    rounds = recommend_wrapping_rounds(features, medium, flute_rule)
    rounds_conf = 1.0

    inner, inner_conf = predict_inner_dimensions(
        features, medium, rounds, flute_spec, registry, use_rules_fallback
    )

    fefco = predict_fefco_style(features, inner, medium, registry, use_rules_fallback)

    return PipelineState(
        features=features,
        medium=medium,
        wrapping_conf=wrapping_conf,
        flute_spec=flute_spec,
        flute_conf=flute_conf,
        paper_gsm=paper_gsm,
        film_thickness_microns=film_microns,
        rounds=rounds,
        rounds_conf=rounds_conf,
        inner=inner,
        inner_conf=inner_conf,
        fefco=fefco,
    )


def _fefco_style_for_code(
    state: PipelineState,
    code: str,
    confidence: float | None = None,
) -> FefcoStyle:
    inner_rec = InnerDimensionRecommendation(
        length_mm=state.inner.length_mm,
        width_mm=state.inner.width_mm,
        height_mm=state.inner.height_mm,
        clearance_mm=0.0,
    )
    efficiency = compute_efficiency_score(state.features, inner_rec, code)
    return FefcoStyle(
        code=code,
        name=FEFCO_NAMES[code],
        efficiency_score=round(efficiency, 4),
        confidence=confidence if confidence is not None else state.fefco.confidence,
    )


def _rank_fefco_codes(state: PipelineState) -> list[tuple[str, float]]:
    inner_rec = InnerDimensionRecommendation(
        length_mm=state.inner.length_mm,
        width_mm=state.inner.width_mm,
        height_mm=state.inner.height_mm,
        clearance_mm=0.0,
    )
    ranked = [
        (code, compute_efficiency_score(state.features, inner_rec, code))
        for code in FEFCO_NAMES
    ]
    ranked.sort(key=lambda item: item[1], reverse=True)
    return ranked


def _protective_fefco_code(state: PipelineState) -> str:
    if state.features.weight_kg > 10.0:
        return "0203"
    if state.medium == WrappingMedium.FLUTE_MEDIUM:
        return "0215"
    return "0203"


def recommend(
    product: ProductInput,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> PackagingRecommendation:
    reg = registry or get_registry()
    state = _run_pipeline(product, reg, use_rules_fallback)
    return _build_recommendation(product, state, state.fefco)


def recommend_options(
    product: ProductInput,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> PackagingOptionsResponse:
    reg = registry or get_registry()
    base_state = _run_pipeline(product, reg, use_rules_fallback)

    recommended = _build_recommendation(product, base_state, base_state.fefco)

    ranked_fefco = _rank_fefco_codes(base_state)
    efficient_code = next(
        (code for code, _ in ranked_fefco if code != base_state.fefco.code),
        ranked_fefco[0][0],
    )
    efficient_fefco = _fefco_style_for_code(base_state, efficient_code, confidence=0.85)
    efficient = _build_recommendation(product, base_state, efficient_fefco)

    protective_rounds = min(base_state.rounds + 1, 6)
    protective_inner, protective_inner_conf = predict_inner_dimensions(
        base_state.features,
        base_state.medium,
        protective_rounds,
        base_state.flute_spec,
        reg,
        use_rules_fallback,
    )
    protective_state = PipelineState(
        features=base_state.features,
        medium=base_state.medium,
        wrapping_conf=base_state.wrapping_conf,
        flute_spec=base_state.flute_spec,
        flute_conf=base_state.flute_conf,
        paper_gsm=base_state.paper_gsm,
        film_thickness_microns=base_state.film_thickness_microns,
        rounds=protective_rounds,
        rounds_conf=base_state.rounds_conf,
        inner=protective_inner,
        inner_conf=protective_inner_conf,
        fefco=base_state.fefco,
    )
    protective_code = _protective_fefco_code(protective_state)
    protective_fefco = _fefco_style_for_code(protective_state, protective_code, confidence=0.8)
    protective = _build_recommendation(product, protective_state, protective_fefco)

    options = [
        PackagingOption(
            id="recommended",
            label="Recommended",
            tagline="Best overall fit from the model pipeline",
            recommendation=recommended,
        ),
        PackagingOption(
            id="efficient",
            label="Space efficient",
            tagline="Minimizes void space inside the box",
            recommendation=efficient,
        ),
        PackagingOption(
            id="protective",
            label="Extra protection",
            tagline="More cushioning and a sturdier box style",
            recommendation=protective,
        ),
    ]

    return PackagingOptionsResponse(inputs=product, options=options)
