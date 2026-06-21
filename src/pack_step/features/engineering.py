from dataclasses import dataclass

from pack_step.domain.models import (
    MATERIAL_FRAGILITY,
    ProductInput,
    ProductMaterial,
    ProductShape,
    SHAPE_SURFACE_FACTOR,
    STANDARD_GSM,
)


@dataclass(frozen=True)
class ProductFeatures:
    length_m: float
    width_m: float
    height_m: float
    weight_kg: float
    length_mm: float
    width_mm: float
    height_mm: float
    volume_m3: float
    density_kg_m3: float
    perimeter_m: float
    aspect_ratio: float
    fragility_proxy: float
    product_material: ProductMaterial
    product_shape: ProductShape
    material_fragility: float
    shape_surface_factor: float


def engineer_features(product: ProductInput) -> ProductFeatures:
    length_m = product.length_m
    width_m = product.width_m
    height_m = product.height_m
    weight_kg = product.weight_kg

    length_mm = length_m * 1000.0
    width_mm = width_m * 1000.0
    height_mm = height_m * 1000.0

    volume_m3 = length_m * width_m * height_m
    density_kg_m3 = weight_kg / volume_m3 if volume_m3 > 0 else 0.0
    perimeter_m = 2.0 * (length_m + width_m)
    aspect_ratio = height_m / width_m if width_m > 0 else 0.0

    material_fragility = MATERIAL_FRAGILITY[product.product_material]
    shape_surface_factor = SHAPE_SURFACE_FACTOR[product.product_shape]

    density_factor = min(density_kg_m3 / 1000.0, 1.0)
    aspect_factor = min(aspect_ratio / 2.0, 1.0)
    weight_factor = min(weight_kg / 20.0, 1.0)
    geometry_fragility = 0.4 * density_factor + 0.3 * aspect_factor + 0.3 * weight_factor
    fragility_proxy = min(
        1.0,
        0.35 * geometry_fragility + 0.45 * material_fragility + 0.20 * weight_factor,
    )

    return ProductFeatures(
        length_m=length_m,
        width_m=width_m,
        height_m=height_m,
        weight_kg=weight_kg,
        length_mm=length_mm,
        width_mm=width_mm,
        height_mm=height_mm,
        volume_m3=volume_m3,
        density_kg_m3=density_kg_m3,
        perimeter_m=perimeter_m,
        aspect_ratio=aspect_ratio,
        fragility_proxy=fragility_proxy,
        product_material=product.product_material,
        product_shape=product.product_shape,
        material_fragility=material_fragility,
        shape_surface_factor=shape_surface_factor,
    )


def features_as_dict(features: ProductFeatures) -> dict[str, float]:
    """Numeric feature columns used by trained CatBoost models."""
    return {
        "length_m": features.length_m,
        "width_m": features.width_m,
        "height_m": features.height_m,
        "weight_kg": features.weight_kg,
        "length_mm": features.length_mm,
        "width_mm": features.width_mm,
        "height_mm": features.height_mm,
        "volume_m3": features.volume_m3,
        "density_kg_m3": features.density_kg_m3,
        "perimeter_m": features.perimeter_m,
        "aspect_ratio": features.aspect_ratio,
        "fragility_proxy": features.fragility_proxy,
    }


def round_to_standard_gsm(value: float) -> int:
    return min(STANDARD_GSM, key=lambda g: abs(g - value))
