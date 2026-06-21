from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
DATA_DIR = PROJECT_ROOT / "models"

BASE_FEATURE_COLS = [
    "length_m",
    "width_m",
    "height_m",
    "weight_kg",
    "length_mm",
    "width_mm",
    "height_mm",
    "volume_m3",
    "density_kg_m3",
    "perimeter_m",
    "aspect_ratio",
    "fragility_proxy",
]


def ensure_models_dir() -> Path:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return MODELS_DIR


def model_path(name: str) -> Path:
    return ensure_models_dir() / name
