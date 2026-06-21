from __future__ import annotations

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier


def _normalize_label(raw: object, classes: list) -> str:
    if isinstance(raw, (str, np.str_)):
        value = str(raw)
    else:
        num = int(raw)
        class_strings = [str(c) for c in classes]
        if str(num) in class_strings:
            value = str(num)
        elif 0 <= num < len(classes):
            value = str(classes[num])
        else:
            value = str(num)

    if value.isdigit() and len(value) < 4 and all(str(c).isdigit() for c in classes):
        return value.zfill(4)
    return value


def predict_classifier_label(
    model: CatBoostClassifier,
    row: pd.DataFrame,
) -> tuple[str, float]:
    raw = model.predict(row).ravel()[0]
    classes = list(model.classes_)
    label = _normalize_label(raw, classes)

    normalized_classes = [_normalize_label(c, classes) for c in classes]
    idx = normalized_classes.index(label)
    confidence = float(model.predict_proba(row)[0][idx])
    return label, confidence
