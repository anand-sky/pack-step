from pathlib import Path

import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from pack_step.data.generate_datasets import save_dataset
from pack_step.paths import BASE_FEATURE_COLS, MODELS_DIR, model_path

ROUNDS_FEATURES = BASE_FEATURE_COLS + ["wrapping_medium", "flute_type"]
CATEGORICAL = ["wrapping_medium", "flute_type"]


def train_rounds_model(
    n_samples: int = 10_000,
    output_path: Path | None = None,
) -> Path:
    csv_path = save_dataset("rounds", MODELS_DIR, n_samples)
    df = pd.read_csv(csv_path)

    X = df[ROUNDS_FEATURES]
    y = df["wrapping_rounds"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = CatBoostRegressor(
        iterations=300,
        depth=5,
        learning_rate=0.08,
        loss_function="RMSE",
        random_seed=42,
        verbose=50,
    )
    model.fit(
        X_train,
        y_train,
        cat_features=CATEGORICAL,
        eval_set=(X_test, y_test),
        early_stopping_rounds=30,
    )

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"Wrapping rounds MAE: {mae:.3f}")

    out = output_path or model_path("wrapping_rounds.cbm")
    model.save_model(str(out))
    print(f"Saved: {out}")
    return out
