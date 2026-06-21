from pack_step.domain.models import ProductShape, WrappingMedium
from pack_step.features.engineering import ProductFeatures
from pack_step.rules.flute_rules import FluteRecommendation


def recommend_wrapping_rounds(
    features: ProductFeatures,
    medium: WrappingMedium,
    flute: FluteRecommendation | None = None,
) -> int:
    """Wrap layer count for transport safety (material, shape, and medium)."""
    perimeter_mm = features.perimeter_m * 1000.0

    if medium == WrappingMedium.PAPER:
        rounds = 1
        if perimeter_mm > 2000 or features.fragility_proxy > 0.6:
            rounds += 1
        if features.density_kg_m3 > 500:
            rounds += 1
    elif medium == WrappingMedium.PLASTIC_FILM:
        rounds = 2
        rounds += int(perimeter_mm // 500)
        if features.fragility_proxy > 0.5:
            rounds += 1
    else:
        rounds = 1
        if features.weight_kg > 8.0:
            rounds += 1
        if features.fragility_proxy > 0.7:
            rounds += 1
        if flute and flute.flute_type.value == "A":
            rounds += 1

    if features.material_fragility >= 0.85:
        rounds += 1
    elif features.material_fragility >= 0.55:
        rounds += 1

    if features.product_shape == ProductShape.CYLINDRICAL:
        rounds += 1
    elif features.product_shape == ProductShape.IRREGULAR:
        rounds += 1

    if features.material_fragility >= 0.85 and features.weight_kg > 5.0:
        rounds += 1

    return max(1, min(6, rounds))
