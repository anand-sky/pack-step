from pack_step.domain.models import ProductInput
from pack_step.pipeline.recommend import recommend


def test_end_to_end_recommendation_structure():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=2.5)
    result = recommend(product)
    assert result.inputs == product
    assert result.calculations.weight_summary.product_weight_kg == 2.5
    assert result.wrapping.rounds >= 1
    assert result.inner_dimensions.length_mm > product.length_m * 1000
    assert result.fefco.name
    assert result.confidence.wrapping >= 0.0


def test_small_retail_fefco():
    product = ProductInput(length_m=0.15, width_m=0.12, height_m=0.08, weight_kg=0.5)
    result = recommend(product)
    assert result.fefco.code == "0427"
