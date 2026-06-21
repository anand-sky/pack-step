from pack_step.domain.models import (
    ProductInput,
    ProductMaterial,
    ProductShape,
    WrappingMedium,
)


def make_product(**kwargs) -> ProductInput:
    defaults = {
        "length_m": 0.4,
        "width_m": 0.3,
        "height_m": 0.25,
        "weight_kg": 8.5,
        "product_material": ProductMaterial.OTHER,
        "product_shape": ProductShape.RECTANGULAR,
        "wrapping_material": WrappingMedium.PAPER,
    }
    defaults.update(kwargs)
    return ProductInput(**defaults)
