from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field, field_validator

if TYPE_CHECKING:
    from pack_step.domain.calculations import StepCalculations


class WrappingMedium(str, Enum):
    PAPER = "paper"
    PLASTIC_FILM = "plastic_film"
    FLUTE_MEDIUM = "flute_medium"


class FluteType(str, Enum):
    E = "E"
    B = "B"
    C = "C"
    A = "A"


FEFCO_NAMES: dict[str, str] = {
    "0201": "Regular Slotted Container",
    "0203": "Full Overlap Slotted",
    "0301": "Tray",
    "0401": "Wrap-around Blank",
    "0427": "Die-cut with tuck flaps",
    "0215": "Half-slotted with cover",
}

STANDARD_GSM = [80, 90, 110, 120, 125, 140, 150, 175, 200]

FLUTE_THICKNESS_MM: dict[str, float] = {
    "E": 1.5,
    "B": 3.0,
    "C": 4.0,
    "A": 5.0,
}

MATERIAL_THICKNESS_MM: dict[str, float] = {
    "paper": 0.15,
    "plastic_film": 0.05,
    "flute_medium": 0.0,  # uses flute thickness instead
}


class ProductInput(BaseModel):
    length_m: float = Field(..., gt=0, le=3.0, description="Product length in meters")
    width_m: float = Field(..., gt=0, le=3.0, description="Product width in meters")
    height_m: float = Field(..., gt=0, le=3.0, description="Product height in meters")
    weight_kg: float = Field(
        ..., gt=0, le=100.0, description="Product weight in kilograms"
    )

    @field_validator("width_m")
    @classmethod
    def width_not_exceed_length(cls, v: float, info) -> float:
        length = info.data.get("length_m")
        if length is not None and v > length:
            raise ValueError("width_m must not exceed length_m")
        return v


class FluteSpec(BaseModel):
    flute_type: FluteType
    outer_liner_gsm: int = Field(..., ge=80, le=200)
    medium_gsm: int = Field(..., ge=80, le=200)
    inner_liner_gsm: int = Field(..., ge=80, le=200)


class WrappingChoice(BaseModel):
    medium: WrappingMedium
    rounds: int = Field(..., ge=1, le=6)
    flute: FluteSpec | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class InnerDimensions(BaseModel):
    length_mm: float = Field(..., gt=0)
    width_mm: float = Field(..., gt=0)
    height_mm: float = Field(..., gt=0)


class FefcoStyle(BaseModel):
    code: str
    name: str
    efficiency_score: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class StepConfidence(BaseModel):
    wrapping: float = Field(default=0.0, ge=0.0, le=1.0)
    flute: float | None = None
    rounds: float = Field(default=0.0, ge=0.0, le=1.0)
    inner_dimensions: float = Field(default=0.0, ge=0.0, le=1.0)
    fefco: float = Field(default=0.0, ge=0.0, le=1.0)


class PackagingRecommendation(BaseModel):
    inputs: ProductInput
    calculations: StepCalculations
    wrapping: WrappingChoice
    inner_dimensions: InnerDimensions
    fefco: FefcoStyle
    confidence: StepConfidence
    model_version: str = "0.1.0"

    @property
    def product(self) -> ProductInput:
        """Backward-compatible alias for basic SI inputs."""
        return self.inputs


class PackagingOption(BaseModel):
    id: str
    label: str
    tagline: str
    recommendation: PackagingRecommendation


class PackagingOptionsResponse(BaseModel):
    inputs: ProductInput
    options: list[PackagingOption] = Field(..., min_length=3)
    model_version: str = "0.1.0"


from pack_step.domain.calculations import StepCalculations

PackagingRecommendation.model_rebuild()
PackagingOption.model_rebuild()
