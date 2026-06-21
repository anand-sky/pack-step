from pathlib import Path

import pandas as pd
from catboost import CatBoostClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from pack_step.data.generate_datasets import save_dataset
from pack_step.paths import BASE_FEATURE_COLS, MODELS_DIR, model_path

FEFCO_FEATURES = BASE_FEATURE_COLS + [
    "wrapping_medium",
    "inner_l_mm",
    "inner_w_mm",
    "inner_h_mm",
]
CATEGORICAL = ["wrapping_medium"]


def train_fefco_model(
    n_samples: int = 10_000,
    output_path: Path | None = None,
) -> Path:
    csv_path = save_dataset("fefco", MODELS_DIR, n_samples)
    df = pd.read_csv(csv_path)
    df["fefco_code"] = df["fefco_code"].astype(str).str.zfill(4)

    X = df[FEFCO_FEATURES]
    y = df["fefco_code"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = CatBoostClassifier(
        iterations=250,
        depth=6,
        learning_rate=0.08,
        loss_function="MultiClass",
        random_seed=42,
        verbose=50,
    )
    model.fit(
        X_train,
        y_train,
        cat_features=CATEGORICAL,
        eval_set=(X_test, y_test),
        early_stopping_rounds=25,
    )

    y_pred = model.predict(X_test).ravel()
    print(f"FEFCO accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
    print(classification_report(y_test, y_pred))

    out = output_path or model_path("fefco_style.cbm")
    model.save_model(str(out))
    print(f"Saved: {out}")
    return out
