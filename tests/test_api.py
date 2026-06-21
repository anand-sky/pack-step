from fastapi.testclient import TestClient

from pack_step.api.app import app
from pack_step.domain.models import WrappingMedium
from pack_step.pipeline.recommend import recommend

from factories import make_product


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "models_ready" in body


def test_recommend_endpoint():
    client = TestClient(app)
    payload = {
        "length_m": 0.4,
        "width_m": 0.3,
        "height_m": 0.25,
        "weight_kg": 8.5,
        "product_material": "ceramic",
        "product_shape": "rectangular",
        "wrapping_material": "paper",
    }
    response = client.post("/v1/recommend", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["inputs"]["weight_kg"] == 8.5
    assert "calculations" in body
    assert body["calculations"]["weight_summary"]["total_packed_weight_kg"] >= 8.5
    assert body["wrapping"]["medium"] == "paper"
    assert body["wrapping"]["paper_gsm"] is not None
    assert 1 <= body["wrapping"]["rounds"] <= 6
    assert body["fefco"]["code"] in {"0201", "0203", "0301", "0401", "0427", "0215"}


def test_pipeline_recommend_rules_fallback():
    product = make_product()
    result = recommend(product, use_rules_fallback=True)
    assert result.wrapping.medium.value in {"paper", "plastic_film", "flute_medium"}
    assert result.inner_dimensions.length_mm > 400
    assert 0.0 <= result.fefco.efficiency_score <= 1.0


def test_pipeline_heavy_item_flute_path():
    product = make_product(
        height_m=0.35,
        weight_kg=16.0,
        wrapping_material=WrappingMedium.FLUTE_MEDIUM,
    )
    result = recommend(product, use_rules_fallback=True)
    assert result.wrapping.medium.value == "flute_medium"
    assert result.wrapping.flute is not None
    assert result.wrapping.flute.flute_type.value == "A"


def test_recommend_options_endpoint():
    client = TestClient(app)
    payload = {
        "length_m": 0.4,
        "width_m": 0.3,
        "height_m": 0.25,
        "weight_kg": 8.5,
        "product_material": "ceramic",
        "product_shape": "rectangular",
        "wrapping_material": "paper",
    }
    response = client.post("/v1/recommend/options", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert len(body["options"]) >= 3
    option_ids = {option["id"] for option in body["options"]}
    assert option_ids == {"recommended", "efficient", "protective"}
    for option in body["options"]:
        rec = option["recommendation"]
        assert rec["fefco"]["code"] in {"0201", "0203", "0301", "0401", "0427", "0215"}
        assert rec["wrapping"]["medium"] in {"paper", "plastic_film", "flute_medium"}
