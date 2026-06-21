import json
from enum import Enum
from pathlib import Path

import typer

from pack_step.data.generate_datasets import DATASET_GENERATORS, save_dataset
from pack_step.domain.models import ProductInput, ProductMaterial, ProductShape, WrappingMedium
from pack_step.inference.model_loader import get_registry
from pack_step.paths import MODELS_DIR, ensure_models_dir
from pack_step.pipeline.recommend import recommend
from pack_step.training.run_all import STEPS, train_all

app = typer.Typer(help="CatBoost packaging recommendation service")


class TrainStep(str, Enum):
    all = "all"
    wrapping = "wrapping"
    flute = "flute"
    rounds = "rounds"
    inner_dims = "inner_dims"
    fefco = "fefco"


class DataStep(str, Enum):
    wrapping = "wrapping"
    flute = "flute"
    rounds = "rounds"
    inner_dims = "inner_dims"
    fefco = "fefco"


@app.command("recommend")
def recommend_cli(
    length: float = typer.Option(..., "--length", help="Product length in meters"),
    width: float = typer.Option(..., "--width", help="Product width in meters"),
    height: float = typer.Option(..., "--height", help="Product height in meters"),
    weight: float = typer.Option(..., "--weight", help="Product weight in kg"),
    material: ProductMaterial = typer.Option(
        ProductMaterial.OTHER, "--material", help="Product material"
    ),
    shape: ProductShape = typer.Option(
        ProductShape.RECTANGULAR, "--shape", help="Product shape"
    ),
    wrapping: WrappingMedium = typer.Option(
        WrappingMedium.PAPER, "--wrapping", help="Wrapping material"
    ),
    models_dir: Path | None = typer.Option(None, "--models-dir", help="Path to model directory"),
) -> None:
    """Recommend wrapping, inner dimensions, and FEFCO box style."""
    product = ProductInput(
        length_m=length,
        width_m=width,
        height_m=height,
        weight_kg=weight,
        product_material=material,
        product_shape=shape,
        wrapping_material=wrapping,
    )
    registry = get_registry(models_dir) if models_dir else get_registry()
    result = recommend(product, registry=registry)
    typer.echo(result.model_dump_json(indent=2))


@app.command("train")
def train_cmd(
    step: TrainStep = typer.Option(TrainStep.all, "--step", help="Training step to run"),
    samples: int = typer.Option(10_000, "--samples", help="Synthetic samples per step"),
) -> None:
    """Train CatBoost models from synthetic rule-based datasets."""
    ensure_models_dir()
    if step == TrainStep.all:
        train_all(samples)
        return
    fn = STEPS[step.value]
    fn(samples)


@app.command("train-data")
def train_data_cmd(
    step: DataStep = typer.Option(..., "--step", help="Dataset step to generate"),
    samples: int = typer.Option(10_000, "--samples", help="Number of samples"),
    output_dir: Path = typer.Option(MODELS_DIR, "--output-dir", help="Output directory"),
) -> None:
    """Generate synthetic training CSV for a pipeline step."""
    if step.value not in DATASET_GENERATORS:
        typer.echo(f"Unknown step: {step.value}", err=True)
        raise typer.Exit(code=1)
    path = save_dataset(step.value, output_dir, samples)
    typer.echo(f"Saved dataset: {path}")


@app.command()
def status(
    models_dir: Path = typer.Option(MODELS_DIR, "--models-dir", help="Path to model directory"),
) -> None:
    """Check whether all trained models are present."""
    registry = get_registry(models_dir)
    ready = registry.is_ready()
    typer.echo(json.dumps({"models_dir": str(models_dir), "models_ready": ready}, indent=2))


if __name__ == "__main__":
    app()
