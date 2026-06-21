from pack_step.domain.models import WrappingMedium
from pack_step.pipeline.recommend import recommend

from factories import make_product


def test_end_to_end_recommendation_structure():
    product = make_product(weight_kg=2.5)
    result = recommend(product)
    assert result.inputs == product
    assert result.calculations.weight_summary.product_weight_kg == 2.5
    assert result.wrapping.rounds >= 1
    assert result.inner_dimensions.length_mm > product.length_m * 1000
    assert result.fefco.name
    assert result.confidence.wrapping >= 0.0


def test_user_wrapping_material_is_respected():
    product = make_product(wrapping_material=WrappingMedium.PLASTIC_FILM)
    result = recommend(product)
    assert result.wrapping.medium == WrappingMedium.PLASTIC_FILM
    assert result.wrapping.film_thickness_microns is not None


def test_paper_wrapping_includes_gsm():
    product = make_product(wrapping_material=WrappingMedium.PAPER)
    result = recommend(product)
    assert result.wrapping.paper_gsm is not None
    assert result.calculations.wrapping_weight.paper_gsm == result.wrapping.paper_gsm


def test_small_retail_fefco():
    product = make_product(length_m=0.15, width_m=0.12, height_m=0.08, weight_kg=0.5)
    result = recommend(product)
    assert result.fefco.code == "0427"
