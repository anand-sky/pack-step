from __future__ import annotations

from typing import TYPE_CHECKING

from pack_step.domain.models import ProductShape, STANDARD_FILM_MICRONS
from pack_step.features.engineering import round_to_standard_gsm

if TYPE_CHECKING:
    from pack_step.features.engineering import ProductFeatures


def round_to_standard_microns(value: float) -> int:
    return min(STANDARD_FILM_MICRONS, key=lambda m: abs(m - value))


def recommend_paper_gsm(features: ProductFeatures) -> int:
    """Kraft wrapping paper GSM per common corrugated-industry practice."""
    frag = features.material_fragility
    if frag >= 0.85:
        raw = 120.0 + features.weight_kg * 4.0
    elif frag >= 0.55:
        raw = 100.0 + features.weight_kg * 2.5
    elif frag >= 0.35:
        raw = 90.0 + features.weight_kg * 2.0
    else:
        raw = 80.0 + features.weight_kg * 1.5

    if features.product_shape == ProductShape.IRREGULAR:
        raw += 10.0
    elif features.product_shape == ProductShape.CYLINDRICAL:
        raw += 5.0

    return round_to_standard_gsm(raw)


def recommend_film_microns(features: ProductFeatures) -> int:
    """Stretch-wrap film thickness (µm) scaled to weight and fragility."""
    if features.weight_kg < 2.0:
        raw = 20.0
    elif features.weight_kg < 10.0:
        raw = 25.0
    else:
        raw = 50.0

    if features.material_fragility >= 0.85:
        raw += 15.0
    elif features.material_fragility >= 0.55:
        raw += 10.0

    if features.product_shape == ProductShape.CYLINDRICAL:
        raw += 5.0
    elif features.product_shape == ProductShape.IRREGULAR:
        raw += 10.0

    return round_to_standard_microns(raw)


def material_thickness_from_gsm(gsm: int) -> float:
    """Approximate single-layer paper thickness in mm (~0.0012 mm per gsm)."""
    return gsm * 0.0012


def material_thickness_from_microns(microns: int) -> float:
    return microns / 1000.0
