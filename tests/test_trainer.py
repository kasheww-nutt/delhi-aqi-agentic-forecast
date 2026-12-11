import pytest

from aqi.agents.trainer import build_models


def test_unknown_model_is_not_silently_skipped():
    cfg = {"seed": 1, "trainer": {"models": ["typo"], "class_weight": None, "optuna_trials": 1}}
    with pytest.raises(ValueError, match="Unknown model: typo"):
        build_models(cfg, {}, None, None, None)
