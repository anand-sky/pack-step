from pack_step.domain.models import WrappingMedium
from pack_step.features.engineering import ProductFeatures


def recommend_wrapping_medium(features: ProductFeatures) -> WrappingMedium:
    if features.density_kg_m3 > 800 or features.weight_kg > 15.0:
        return WrappingMedium.FLUTE_MEDIUM
    if features.density_kg_m3 < 200 and 0.5 <= features.weight_kg <= 10.0:
        return WrappingMedium.PLASTIC_FILM
    return WrappingMedium.PAPER
