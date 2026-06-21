from pydantic import BaseModel, Field

from pack_step.domain.models import FluteSpec, ProductInput, WrappingMedium


class DerivedFeaturesCalculation(BaseModel):
    length_mm: float
    width_mm: float
    height_mm: float
    volume_m3: float
    density_kg_m3: float
    perimeter_m: float
    aspect_ratio: float
    fragility_proxy: float
    product_material: str
    product_shape: str
    material_fragility: float


class WrappingMediumCalculation(BaseModel):
    medium: WrappingMedium
    confidence: float = Field(..., ge=0.0, le=1.0)


class FluteSpecCalculation(BaseModel):
    flute_type: str
    outer_liner_gsm: int
    medium_gsm: int
    inner_liner_gsm: int
    total_board_gsm: int
    flute_thickness_mm: float
    confidence: float = Field(..., ge=0.0, le=1.0)


class WrappingRoundsCalculation(BaseModel):
    rounds: int = Field(..., ge=1, le=6)
    confidence: float = Field(..., ge=0.0, le=1.0)


class WrappingWeightCalculation(BaseModel):
    wrap_surface_area_m2: float
    effective_gsm: float
    gsm_per_layer: float
    paper_gsm: int | None = None
    film_thickness_microns: int | None = None
    rounds: int
    wrapping_weight_kg: float
    weight_increase_kg: float


class InnerDimensionsCalculation(BaseModel):
    base_clearance_mm: float
    material_thickness_mm_per_layer: float
    rounds: int
    clearance_per_side_mm: float
    top_padding_mm: float
    product_length_mm: float
    product_width_mm: float
    product_height_mm: float
    rule_inner_length_mm: float
    rule_inner_width_mm: float
    rule_inner_height_mm: float
    predicted_inner_length_mm: float
    predicted_inner_width_mm: float
    predicted_inner_height_mm: float
    length_increase_mm: float
    width_increase_mm: float
    height_increase_mm: float
    confidence: float = Field(..., ge=0.0, le=1.0)


class WeightSummaryCalculation(BaseModel):
    product_weight_kg: float
    wrapping_weight_kg: float
    total_packed_weight_kg: float
    weight_increase_percent: float


class FefcoCalculation(BaseModel):
    code: str
    name: str
    product_volume_m3: float
    inner_box_volume_m3: float
    volume_waste_ratio: float
    efficiency_score: float
    confidence: float = Field(..., ge=0.0, le=1.0)


class StepCalculations(BaseModel):
    derived_features: DerivedFeaturesCalculation
    wrapping_medium: WrappingMediumCalculation
    flute_spec: FluteSpecCalculation | None = None
    wrapping_rounds: WrappingRoundsCalculation
    wrapping_weight: WrappingWeightCalculation
    inner_dimensions: InnerDimensionsCalculation
    weight_summary: WeightSummaryCalculation
    fefco: FefcoCalculation
