import pandas as pd

from pack_step.domain.models import FluteSpec, InnerDimensions, WrappingMedium
from pack_step.features.engineering import ProductFeatures, features_as_dict
from pack_step.inference.model_loader import ModelRegistry
from pack_step.rules.flute_rules import FluteRecommendation
from pack_step.rules.inner_dim_rules import recommend_inner_dimensions


def _flute_to_rule_spec(flute: FluteSpec) -> FluteRecommendation:
    from pack_step.domain.models import FluteType

    return FluteRecommendation(
        flute_type=FluteType(flute.flute_type.value),
        outer_liner_gsm=flute.outer_liner_gsm,
        medium_gsm=flute.medium_gsm,
        inner_liner_gsm=flute.inner_liner_gsm,
    )


def predict_inner_dimensions(
    features: ProductFeatures,
    medium: WrappingMedium,
    rounds: int,
    flute: FluteSpec | None = None,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> tuple[InnerDimensions, float]:
    if registry is None:
        from pack_step.inference.model_loader import get_registry

        registry = get_registry()

    flute_rule = _flute_to_rule_spec(flute) if flute else None

    try:
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["flute_type"] = flute.flute_type.value if flute else "none"
        row["wrapping_rounds"] = rounds
        df = pd.DataFrame([row])

        length = float(registry.inner_dim("l").predict(df)[0])
        width = float(registry.inner_dim("w").predict(df)[0])
        height = float(registry.inner_dim("h").predict(df)[0])

        rule_inner = recommend_inner_dimensions(features, medium, rounds, flute_rule)
        errors = [
            abs(length - rule_inner.length_mm),
            abs(width - rule_inner.width_mm),
            abs(height - rule_inner.height_mm),
        ]
        avg_error = sum(errors) / len(errors)
        confidence = max(0.0, 1.0 - avg_error / 20.0)

        return (
            InnerDimensions(length_mm=length, width_mm=width, height_mm=height),
            confidence,
        )
    except FileNotFoundError:
        if not use_rules_fallback:
            raise
        inner = recommend_inner_dimensions(features, medium, rounds, flute_rule)
        return (
            InnerDimensions(
                length_mm=inner.length_mm,
                width_mm=inner.width_mm,
                height_mm=inner.height_mm,
            ),
            1.0,
        )
