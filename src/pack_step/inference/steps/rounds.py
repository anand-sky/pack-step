import math

import pandas as pd

from pack_step.domain.models import FluteSpec, WrappingMedium
from pack_step.features.engineering import ProductFeatures, features_as_dict
from pack_step.inference.model_loader import ModelRegistry
from pack_step.rules.flute_rules import FluteRecommendation
from pack_step.rules.rounds_rules import recommend_wrapping_rounds


def _flute_to_rule_spec(flute: FluteSpec) -> FluteRecommendation:
    from pack_step.domain.models import FluteType

    return FluteRecommendation(
        flute_type=FluteType(flute.flute_type.value),
        outer_liner_gsm=flute.outer_liner_gsm,
        medium_gsm=flute.medium_gsm,
        inner_liner_gsm=flute.inner_liner_gsm,
    )


def predict_wrapping_rounds(
    features: ProductFeatures,
    medium: WrappingMedium,
    flute: FluteSpec | None = None,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> tuple[int, float]:
    if registry is None:
        from pack_step.inference.model_loader import get_registry

        registry = get_registry()

    flute_rule = _flute_to_rule_spec(flute) if flute else None

    try:
        model = registry.wrapping_rounds()
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["flute_type"] = flute.flute_type.value if flute else "none"
        df = pd.DataFrame([row])
        raw = float(model.predict(df)[0])
        rounds = max(1, min(6, round(raw)))
        confidence = 1.0 - min(abs(raw - rounds) / 6.0, 1.0)
        return rounds, confidence
    except FileNotFoundError:
        if not use_rules_fallback:
            raise
        rounds = recommend_wrapping_rounds(features, medium, flute_rule)
        return rounds, 1.0
