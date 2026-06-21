from pathlib import Path

import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from pack_step.data.generate_datasets import save_dataset
from pack_step.paths import BASE_FEATURE_COLS, MODELS_DIR, model_path

INNER_FEATURES = BASE_FEATURE_COLS + ["wrapping_medium", "flute_type", "wrapping_rounds"]
CATEGORICAL = ["wrapping_medium", "flute_type"]
TARGETS = ["inner_l_mm", "inner_w_mm", "inner_h_mm"]


def train_inner_dims_models(
    n_samples: int = 10_000,
    output_dir: Path | None = None,
) -> dict[str, Path]:
    csv_path = save_dataset("inner_dims", MODELS_DIR, n_samples)
    df = pd.read_csv(csv_path)

    X = df[INNER_FEATURES]
    saved: dict[str, Path] = {}

    for target in TARGETS:
        y = df[target]
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        model = CatBoostRegressor(
            iterations=400,
            depth=6,
            learning_rate=0.05,
            loss_function="RMSE",
            random_seed=42,
            verbose=50,
        )
        model.fit(
            X_train,
            y_train,
            cat_features=CATEGORICAL,
            eval_set=(X_test, y_test),
            early_stopping_rounds=40,
        )

        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        print(f"{target} MAE: {mae:.2f} mm")

        path = model_path(f"{target}.cbm")
        model.save_model(str(path))
        saved[target] = path

    return saved
