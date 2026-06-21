from pathlib import Path

import pandas as pd
from catboost import CatBoostClassifier, CatBoostRegressor
from sklearn.metrics import accuracy_score, classification_report, mean_absolute_error
from sklearn.model_selection import train_test_split

from pack_step.data.generate_datasets import save_dataset
from pack_step.paths import BASE_FEATURE_COLS, MODELS_DIR, model_path


def train_flute_models(
    n_samples: int = 10_000,
    output_dir: Path | None = None,
) -> dict[str, Path]:
    out_dir = output_dir or MODELS_DIR
    csv_path = save_dataset("flute", out_dir, n_samples)
    df = pd.read_csv(csv_path)

    X = df[BASE_FEATURE_COLS]
    y_type = df["flute_type"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_type, test_size=0.2, random_state=42, stratify=y_type
    )

    classifier = CatBoostClassifier(
        iterations=200,
        depth=5,
        learning_rate=0.1,
        loss_function="MultiClass",
        random_seed=42,
        verbose=50,
    )
    classifier.fit(X_train, y_train, eval_set=(X_test, y_test), early_stopping_rounds=20)

    y_pred = classifier.predict(X_test).ravel()
    print(f"Flute type accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
    print(classification_report(y_test, y_pred))

    type_path = model_path("flute_type.cbm")
    classifier.save_model(str(type_path))

    saved: dict[str, Path] = {"flute_type": type_path}
    for col in ["outer_liner_gsm", "medium_gsm", "inner_liner_gsm"]:
        regressor = CatBoostRegressor(
            iterations=300,
            depth=5,
            learning_rate=0.08,
            loss_function="RMSE",
            random_seed=42,
            verbose=50,
        )
        y = df[col]
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
        regressor.fit(X_tr, y_tr, eval_set=(X_te, y_te), early_stopping_rounds=30)
        mae = mean_absolute_error(y_te, regressor.predict(X_te))
        print(f"{col} MAE: {mae:.2f} gsm")
        path = model_path(f"flute_{col}.cbm")
        regressor.save_model(str(path))
        saved[col] = path

    return saved
