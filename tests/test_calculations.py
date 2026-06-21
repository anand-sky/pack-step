import pytest

from pack_step.domain.models import ProductInput, WrappingMedium
from pack_step.pipeline.recommend import recommend


def test_calculations_include_basic_inputs():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.5)
    result = recommend(product)
    assert result.inputs == product
    assert result.inputs.weight_kg == 8.5


def test_derived_features_in_calculations():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.5)
    result = recommend(product)
    derived = result.calculations.derived_features
    assert derived.length_mm == pytest.approx(400.0)
    assert derived.volume_m3 == pytest.approx(0.03)
    assert 0.0 <= derived.fragility_proxy <= 1.0


def test_wrapping_weight_increases_with_rounds():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=2.5)
    result = recommend(product)
    ww = result.calculations.wrapping_weight
    summary = result.calculations.weight_summary
    assert ww.wrapping_weight_kg > 0
    assert ww.weight_increase_kg == ww.wrapping_weight_kg
    assert summary.total_packed_weight_kg == pytest.approx(
        summary.product_weight_kg + summary.wrapping_weight_kg
    )
    assert summary.weight_increase_percent > 0


def test_flute_medium_weight_uses_total_board_gsm():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.35, weight_kg=16.0)
    result = recommend(product)
    assert result.wrapping.medium == WrappingMedium.FLUTE_MEDIUM
    flute_calc = result.calculations.flute_spec
    assert flute_calc is not None
    assert flute_calc.total_board_gsm == (
        flute_calc.outer_liner_gsm + flute_calc.medium_gsm + flute_calc.inner_liner_gsm
    )
    assert result.calculations.wrapping_weight.effective_gsm == pytest.approx(
        float(flute_calc.total_board_gsm)
    )


def test_inner_dimension_calculation_breakdown():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.5)
    result = recommend(product)
    inner_calc = result.calculations.inner_dimensions
    assert inner_calc.rule_inner_length_mm == pytest.approx(
        inner_calc.product_length_mm + 2 * inner_calc.clearance_per_side_mm
    )
    assert inner_calc.rule_inner_height_mm == pytest.approx(
        inner_calc.product_height_mm + 2 * inner_calc.clearance_per_side_mm + inner_calc.top_padding_mm
    )
    assert inner_calc.predicted_inner_length_mm == result.inner_dimensions.length_mm
    assert inner_calc.length_increase_mm == pytest.approx(
        inner_calc.predicted_inner_length_mm - inner_calc.product_length_mm
    )


def test_fefco_calculation_volumes():
    product = ProductInput(length_m=0.4, width_m=0.3, height_m=0.25, weight_kg=8.5)
    result = recommend(product)
    fefco_calc = result.calculations.fefco
    assert fefco_calc.product_volume_m3 == pytest.approx(0.03)
    assert fefco_calc.inner_box_volume_m3 > fefco_calc.product_volume_m3
    assert fefco_calc.volume_waste_ratio > 0
    assert fefco_calc.efficiency_score == result.fefco.efficiency_score
