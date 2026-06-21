from pathlib import Path

import numpy as np
import pandas as pd

from pack_step.domain.models import ProductInput, ProductMaterial, ProductShape, WrappingMedium
from pack_step.features.engineering import engineer_features, features_as_dict
from pack_step.rules.fefco_rules import recommend_fefco_style
from pack_step.rules.flute_rules import recommend_flute_spec, recommend_flute_type
from pack_step.rules.inner_dim_rules import recommend_inner_dimensions
from pack_step.rules.rounds_rules import recommend_wrapping_rounds
from pack_step.rules.wrapping_rules import recommend_wrapping_medium

DEFAULT_SAMPLES = 10_000
RANDOM_SEED = 42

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


def _random_products(n_samples: int, rng: np.random.Generator) -> list[ProductInput]:
    products: list[ProductInput] = []
    while len(products) < n_samples:
        length_m = float(rng.uniform(0.1, 0.8))
        width_m = float(rng.uniform(0.1, min(0.6, length_m)))
        height_m = float(rng.uniform(0.05, 0.5))
        weight_kg = float(rng.uniform(0.1, 25.0))
        try:
            products.append(
                ProductInput(
                    length_m=length_m,
                    width_m=width_m,
                    height_m=height_m,
                    weight_kg=weight_kg,
                    product_material=ProductMaterial(
                        rng.choice([material.value for material in ProductMaterial])
                    ),
                    product_shape=ProductShape(
                        rng.choice([shape.value for shape in ProductShape])
                    ),
                    wrapping_material=WrappingMedium(
                        rng.choice([medium.value for medium in WrappingMedium])
                    ),
                )
            )
        except ValueError:
            continue
    return products


def generate_wrapping_dataset(n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)
    rows = []
    for product in _random_products(n_samples, rng):
        features = engineer_features(product)
        medium = recommend_wrapping_medium(features)
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        rows.append(row)
    return pd.DataFrame(rows)


def generate_flute_dataset(n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED + 1)
    rows = []
    for product in _random_products(n_samples, rng):
        features = engineer_features(product)
        if recommend_wrapping_medium(features) != WrappingMedium.FLUTE_MEDIUM:
            continue
        spec = recommend_flute_spec(features)
        row = features_as_dict(features)
        row["flute_type"] = spec.flute_type.value
        row["outer_liner_gsm"] = spec.outer_liner_gsm
        row["medium_gsm"] = spec.medium_gsm
        row["inner_liner_gsm"] = spec.inner_liner_gsm
        rows.append(row)
        if len(rows) >= n_samples:
            break
    return pd.DataFrame(rows)


def generate_rounds_dataset(n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED + 2)
    rows = []
    for product in _random_products(n_samples, rng):
        features = engineer_features(product)
        medium = recommend_wrapping_medium(features)
        flute = recommend_flute_spec(features) if medium == WrappingMedium.FLUTE_MEDIUM else None
        rounds = recommend_wrapping_rounds(features, medium, flute)
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["flute_type"] = flute.flute_type.value if flute else "none"
        row["wrapping_rounds"] = rounds
        rows.append(row)
    return pd.DataFrame(rows)


def generate_inner_dims_dataset(n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED + 3)
    rows = []
    for product in _random_products(n_samples, rng):
        features = engineer_features(product)
        medium = recommend_wrapping_medium(features)
        flute = recommend_flute_spec(features) if medium == WrappingMedium.FLUTE_MEDIUM else None
        rounds = recommend_wrapping_rounds(features, medium, flute)
        inner = recommend_inner_dimensions(features, medium, rounds, flute)
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["flute_type"] = flute.flute_type.value if flute else "none"
        row["wrapping_rounds"] = rounds
        row["inner_l_mm"] = inner.length_mm
        row["inner_w_mm"] = inner.width_mm
        row["inner_h_mm"] = inner.height_mm
        rows.append(row)
    return pd.DataFrame(rows)


def generate_fefco_dataset(n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED + 4)
    rows = []
    for product in _random_products(n_samples, rng):
        features = engineer_features(product)
        medium = recommend_wrapping_medium(features)
        flute = recommend_flute_spec(features) if medium == WrappingMedium.FLUTE_MEDIUM else None
        rounds = recommend_wrapping_rounds(features, medium, flute)
        inner = recommend_inner_dimensions(features, medium, rounds, flute)
        fefco = recommend_fefco_style(features, inner, medium)
        row = features_as_dict(features)
        row["wrapping_medium"] = medium.value
        row["inner_l_mm"] = inner.length_mm
        row["inner_w_mm"] = inner.width_mm
        row["inner_h_mm"] = inner.height_mm
        row["fefco_code"] = fefco.code
        row["efficiency_score"] = fefco.efficiency_score
        rows.append(row)
    return pd.DataFrame(rows)


DATASET_GENERATORS = {
    "wrapping": generate_wrapping_dataset,
    "flute": generate_flute_dataset,
    "rounds": generate_rounds_dataset,
    "inner_dims": generate_inner_dims_dataset,
    "fefco": generate_fefco_dataset,
}


def generate_dataset(step: str, n_samples: int = DEFAULT_SAMPLES) -> pd.DataFrame:
    if step not in DATASET_GENERATORS:
        raise ValueError(f"Unknown step: {step}. Choose from {list(DATASET_GENERATORS)}")
    return DATASET_GENERATORS[step](n_samples)


def save_dataset(step: str, output_dir: Path, n_samples: int = DEFAULT_SAMPLES) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    df = generate_dataset(step, n_samples)
    path = output_dir / f"{step}_dataset.csv"
    df.to_csv(path, index=False)
    return path
