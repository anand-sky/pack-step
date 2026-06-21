from fastapi import APIRouter, Request

from pack_step.domain.models import (
    PackagingOptionsResponse,
    PackagingRecommendation,
    ProductInput,
)
from pack_step.pipeline.recommend import recommend, recommend_options

router = APIRouter()


@router.get("/health")
def health(request: Request) -> dict:
    return {
        "status": "ok",
        "models_ready": getattr(request.app.state, "models_ready", False),
    }


@router.post("/v1/recommend", response_model=PackagingRecommendation)
def recommend_packaging(product: ProductInput) -> PackagingRecommendation:
    return recommend(product)


@router.post("/v1/recommend/options", response_model=PackagingOptionsResponse)
def recommend_packaging_options(product: ProductInput) -> PackagingOptionsResponse:
    return recommend_options(product)
