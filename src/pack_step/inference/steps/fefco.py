import pandas as pd

from pack_step.domain.models import FEFCO_NAMES, FefcoStyle, InnerDimensions, WrappingMedium
from pack_step.features.engineering import ProductFeatures, features_as_dict
from pack_step.inference.model_loader import ModelRegistry
from pack_step.inference.utils import predict_classifier_label
from pack_step.rules.fefco_rules import compute_efficiency_score, recommend_fefco_style
from pack_step.rules.inner_dim_rules import InnerDimensionRecommendation


def predict_fefco_style(
    features: ProductFeatures,
    inner: InnerDimensions,
    medium: WrappingMedium,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> FefcoStyle:
    if registry is None:
        from pack_step.inference.model_loader import get_registry

        registry = get_registry()

    inner_rec = InnerDimensionRecommendation(
        length_mm=inner.length_mm,
        width_mm=inner.width_mm,
        height_mm=inner.height_mm,
        clearance_mm=0.0,
    )

    try:
        model = registry.fefco_style()
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["inner_l_mm"] = inner.length_mm
        row["inner_w_mm"] = inner.width_mm
        row["inner_h_mm"] = inner.height_mm
        df = pd.DataFrame([row])

        code, confidence = predict_classifier_label(model, df)
        efficiency = compute_efficiency_score(features, inner_rec, code)

        return FefcoStyle(
            code=code,
            name=FEFCO_NAMES.get(code, code),
            efficiency_score=round(efficiency, 4),
            confidence=confidence,
        )
    except FileNotFoundError:
        if not use_rules_fallback:
            raise
        rule = recommend_fefco_style(features, inner_rec, medium)
        return FefcoStyle(
            code=rule.code,
            name=rule.name,
            efficiency_score=rule.efficiency_score,
            confidence=1.0,
        )
