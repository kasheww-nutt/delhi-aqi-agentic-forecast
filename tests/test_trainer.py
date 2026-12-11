import pandas as pd
import pytest

from aqi.agents.trainer import active_columns, build_models, tune_lgbm


def test_unknown_model_is_not_silently_skipped():
    cfg = {"seed": 1, "trainer": {"models": ["typo"], "class_weight": None, "optuna_trials": 1}}
    with pytest.raises(ValueError, match="Unknown model: typo"):
        build_models(cfg, {}, None, None, None)


def test_tuning_requires_an_earlier_training_period():
    X = pd.DataFrame({"value": [1, 2]})
    y = pd.Series([0, 1])
    dates = pd.Series(pd.to_datetime(["2024-01-01", "2024-02-01"]))
    with pytest.raises(ValueError, match="non-empty training"):
        tune_lgbm(X, y, dates, seed=1, trials=1, class_weight=None, space={})


def test_training_requires_at_least_one_enabled_feature():
    registry = [{"name": "x", "group": "history"}]
    with pytest.raises(ValueError, match="No features"):
        active_columns(registry, {"history": False})
    assert active_columns(registry, {"history": True}) == ["x"]
