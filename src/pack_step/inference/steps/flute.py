import pandas as pd

from pack_step.domain.models import FluteSpec, FluteType
from pack_step.features.engineering import ProductFeatures, features_as_dict, round_to_standard_gsm
from pack_step.inference.model_loader import ModelRegistry
from pack_step.inference.utils import predict_classifier_label
from pack_step.rules.flute_rules import recommend_flute_spec


def predict_flute_spec(
    features: ProductFeatures,
    registry: ModelRegistry | None = None,
    use_rules_fallback: bool = True,
) -> tuple[FluteSpec, float]:
    if registry is None:
        from pack_step.inference.model_loader import get_registry

        registry = get_registry()

    try:
        model = registry.flute_type()
        row = pd.DataFrame([features_as_dict(features)])
        flute_label, type_conf = predict_classifier_label(model, row)
        flute_type = FluteType(flute_label)

        grammage: dict[str, int] = {}
        for layer in ["outer_liner_gsm", "medium_gsm", "inner_liner_gsm"]:
            reg = registry.flute_grammage(layer)
            raw = float(reg.predict(row)[0])
            grammage[layer] = round_to_standard_gsm(raw)

        spec = FluteSpec(
            flute_type=flute_type,
            outer_liner_gsm=grammage["outer_liner_gsm"],
            medium_gsm=grammage["medium_gsm"],
            inner_liner_gsm=grammage["inner_liner_gsm"],
        )
        return spec, type_conf
    except FileNotFoundError:
        if not use_rules_fallback:
            raise
        rule_spec = recommend_flute_spec(features)
        spec = FluteSpec(
            flute_type=rule_spec.flute_type,
            outer_liner_gsm=rule_spec.outer_liner_gsm,
            medium_gsm=rule_spec.medium_gsm,
            inner_liner_gsm=rule_spec.inner_liner_gsm,
        )
        return spec, 1.0
