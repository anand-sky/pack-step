from pathlib import Path

from catboost import CatBoostClassifier, CatBoostRegressor

from pack_step.paths import MODELS_DIR, ensure_models_dir


class ModelRegistry:
    def __init__(self, models_dir: Path | None = None):
        self.models_dir = models_dir or ensure_models_dir()
        self._cache: dict[str, CatBoostClassifier | CatBoostRegressor] = {}

    def _load(self, filename: str) -> CatBoostClassifier | CatBoostRegressor:
        if filename in self._cache:
            return self._cache[filename]

        path = self.models_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Model not found: {path}")

        if filename.endswith("_type.cbm") or filename.endswith("_medium.cbm") or filename.endswith("_style.cbm"):
            model: CatBoostClassifier | CatBoostRegressor = CatBoostClassifier()
        else:
            model = CatBoostRegressor()

        model.load_model(str(path))
        self._cache[filename] = model
        return model

    def wrapping_medium(self) -> CatBoostClassifier:
        return self._load("wrapping_medium.cbm")  # type: ignore[return-value]

    def flute_type(self) -> CatBoostClassifier:
        return self._load("flute_type.cbm")  # type: ignore[return-value]

    def flute_grammage(self, layer: str) -> CatBoostRegressor:
        return self._load(f"flute_{layer}.cbm")  # type: ignore[return-value]

    def wrapping_rounds(self) -> CatBoostRegressor:
        return self._load("wrapping_rounds.cbm")  # type: ignore[return-value]

    def inner_dim(self, axis: str) -> CatBoostRegressor:
        return self._load(f"inner_{axis}_mm.cbm")  # type: ignore[return-value]

    def fefco_style(self) -> CatBoostClassifier:
        return self._load("fefco_style.cbm")  # type: ignore[return-value]

    def is_ready(self) -> bool:
        required = [
            "wrapping_medium.cbm",
            "flute_type.cbm",
            "flute_outer_liner_gsm.cbm",
            "flute_medium_gsm.cbm",
            "flute_inner_liner_gsm.cbm",
            "wrapping_rounds.cbm",
            "inner_l_mm.cbm",
            "inner_w_mm.cbm",
            "inner_h_mm.cbm",
            "fefco_style.cbm",
        ]
        return all((self.models_dir / name).exists() for name in required)


_registry: ModelRegistry | None = None


def get_registry(models_dir: Path | None = None) -> ModelRegistry:
    global _registry
    if models_dir is not None:
        return ModelRegistry(models_dir)
    if _registry is None:
        _registry = ModelRegistry(MODELS_DIR)
    return _registry
