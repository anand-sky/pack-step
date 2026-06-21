from pack_step.training.train_fefco import train_fefco_model
from pack_step.training.train_flute import train_flute_models
from pack_step.training.train_inner_dims import train_inner_dims_models
from pack_step.training.train_rounds import train_rounds_model
from pack_step.training.train_wrapping import train_wrapping_model

STEPS = {
    "wrapping": lambda n: train_wrapping_model(n),
    "flute": lambda n: train_flute_models(n),
    "rounds": lambda n: train_rounds_model(n),
    "inner_dims": lambda n: train_inner_dims_models(n),
    "fefco": lambda n: train_fefco_model(n),
}


def train_all(n_samples: int = 10_000) -> None:
    for name, fn in STEPS.items():
        print(f"\n{'=' * 60}\nTraining: {name}\n{'=' * 60}")
        fn(n_samples)
    print("\nAll models trained.")
