import pandas as pd

from pack_step.domain.models import WrappingChoice, WrappingMedium
from pack_step.features.engineering import ProductFeatures, features_as_dict
from pack_step.inference.model_loader import ModelRegistry
from pack_step.inference.utils import predict_classifier_label
from pack_step.rules.wrapping_rules import recommend_wrapping_medium


def predict_wrapping_medium(
    features: ProductFeatures,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> WrappingChoice:
    if registry is None:
        from pack_step.inference.model_loader import get_registry

        registry = get_registry()

    try:
        model = registry.wrapping_medium()
        row = pd.DataFrame([features_as_dict(features)])
        medium_str, proba = predict_classifier_label(model, row)
        medium = WrappingMedium(medium_str)
        return WrappingChoice(medium=medium, rounds=1, confidence=proba)
    except FileNotFoundError:
        if not use_rules_fallback:
            raise
        medium = recommend_wrapping_medium(features)
        return WrappingChoice(medium=medium, rounds=1, confidence=1.0)
