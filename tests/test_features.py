import pytest

from pack_step.features.engineering import engineer_features, round_to_standard_gsm

from factories import make_product


def test_si_to_mm_conversion():
    product = make_product(weight_kg=2.5)
    features = engineer_features(product)
    assert features.length_mm == pytest.approx(400.0)
    assert features.width_mm == pytest.approx(300.0)
    assert features.height_mm == pytest.approx(250.0)


def test_derived_features():
    product = make_product(weight_kg=2.5)
    features = engineer_features(product)
    assert features.volume_m3 == pytest.approx(0.03)
    assert features.density_kg_m3 == pytest.approx(2.5 / 0.03)
    assert features.perimeter_m == pytest.approx(1.4)
    assert features.aspect_ratio == pytest.approx(0.25 / 0.3)


def test_material_fragility_in_features():
    from pack_step.domain.models import ProductMaterial

    product = make_product(product_material=ProductMaterial.GLASS)
    features = engineer_features(product)
    assert features.material_fragility == pytest.approx(0.95)


def test_fragility_proxy_bounded():
    product = make_product(length_m=0.5, width_m=0.4, height_m=0.3, weight_kg=15.0)
    features = engineer_features(product)
    assert 0.0 <= features.fragility_proxy <= 1.0


def test_round_to_standard_gsm():
    assert round_to_standard_gsm(118) == 120
    assert round_to_standard_gsm(152) == 150
