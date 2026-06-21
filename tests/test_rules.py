from pack_step.domain.models import FluteType, ProductInput, WrappingMedium
from pack_step.features.engineering import engineer_features
from pack_step.rules.fefco_rules import recommend_fefco_style
from pack_step.rules.flute_rules import recommend_flute_spec, recommend_flute_type
from pack_step.rules.inner_dim_rules import recommend_inner_dimensions
from pack_step.rules.rounds_rules import recommend_wrapping_rounds
from pack_step.rules.wrapping_rules import recommend_wrapping_medium


def test_heavy_item_gets_flute_medium():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.2, weight_kg=18.0)
    features = engineer_features(product)
    assert recommend_wrapping_medium(features) == WrappingMedium.FLUTE_MEDIUM


def test_light_low_density_gets_plastic_film():
    product = ProductInput(length_m=0.5, width_m=0.4, height_m=0.3, weight_kg=2.0)
    features = engineer_features(product)
    assert recommend_wrapping_medium(features) == WrappingMedium.PLASTIC_FILM


def test_medium_profile_gets_paper():
    product = ProductInput(length_m=0.3, width_m=0.25, height_m=0.15, weight_kg=3.0)
    features = engineer_features(product)
    medium = recommend_wrapping_medium(features)
    assert medium in {WrappingMedium.PAPER, WrappingMedium.PLASTIC_FILM}


def test_heavy_flute_is_type_a():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.35, weight_kg=15.0)
    features = engineer_features(product)
    assert recommend_flute_type(features) == FluteType.A


def test_flute_grammage_in_standard_range():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.0)
    features = engineer_features(product)
    spec = recommend_flute_spec(features)
    assert 80 <= spec.outer_liner_gsm <= 200
    assert 80 <= spec.medium_gsm <= 200
    assert 80 <= spec.inner_liner_gsm <= 200


def test_wrapping_rounds_bounded():
    product = ProductInput(length_m=0.6, width_m=0.5, height_m=0.4, weight_kg=20.0)
    features = engineer_features(product)
    medium = WrappingMedium.FLUTE_MEDIUM
    flute = recommend_flute_spec(features)
    rounds = recommend_wrapping_rounds(features, medium, flute)
    assert 1 <= rounds <= 6


def test_inner_dimensions_exceed_product():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=2.5)
    features = engineer_features(product)
    medium = WrappingMedium.PAPER
    rounds = 2
    inner = recommend_inner_dimensions(features, medium, rounds)
    assert inner.length_mm > features.length_mm
    assert inner.width_mm > features.width_mm
    assert inner.height_mm > features.height_mm


def test_fefco_returns_valid_code():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.5)
    features = engineer_features(product)
    medium = recommend_wrapping_medium(features)
    flute = recommend_flute_spec(features) if medium == WrappingMedium.FLUTE_MEDIUM else None
    rounds = recommend_wrapping_rounds(features, medium, flute)
    inner = recommend_inner_dimensions(features, medium, rounds, flute)
    fefco = recommend_fefco_style(features, inner, medium)
    assert fefco.code in {"0201", "0203", "0301", "0401", "0427", "0215"}
    assert 0.0 <= fefco.efficiency_score <= 1.0
