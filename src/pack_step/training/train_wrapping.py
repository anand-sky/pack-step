from pathlib import Path

import pandas as pd
from catboost import CatBoostClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from pack_step.data.generate_datasets import save_dataset
from pack_step.paths import BASE_FEATURE_COLS, MODELS_DIR, model_path


def train_wrapping_model(
    n_samples: int = 10_000,
    output_path: Path | None = None,
) -> Path:
    csv_path = save_dataset("wrapping", MODELS_DIR, n_samples)
    df = pd.read_csv(csv_path)

    X = df[BASE_FEATURE_COLS]
    y = df["wrapping_medium"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = CatBoostClassifier(
        iterations=200,
        depth=5,
        learning_rate=0.1,
        loss_function="MultiClass",
        random_seed=42,
        verbose=50,
    )
    model.fit(X_train, y_train, eval_set=(X_test, y_test), early_stopping_rounds=20)

    y_pred = model.predict(X_test).ravel()
    print(f"Wrapping medium accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
    print(classification_report(y_test, y_pred))

    out = output_path or model_path("wrapping_medium.cbm")
    model.save_model(str(out))
    print(f"Saved: {out}")
    return out
