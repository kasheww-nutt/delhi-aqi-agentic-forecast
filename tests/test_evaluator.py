import pickle

import pandas as pd

from aqi.agents.evaluator import run
from aqi.agents.trainer import Persistence
from aqi.ledger import Ledger


def test_persistence_only_validation_selects_baseline(tmp_path):
    ledger = Ledger("test", runs_dir=tmp_path)
    frame = pd.DataFrame({"bucket_t0": [0, 1, 4], "target": [0, 1, 4]})
    train, val = tmp_path / "train.parquet", tmp_path / "val.parquet"
    frame.to_parquet(train)
    frame.to_parquet(val)
    models = tmp_path / "models.pkl"
    with models.open("wb") as f:
        pickle.dump({"columns": ["bucket_t0"], "models": {"persistence": Persistence()}}, f)
    state = {"config": {"loop": {"primary_metric": "macro_f1"}},
             "paths": {"models": str(models), "train": str(train), "val": str(val)},
             "iteration": 1, "feature_groups": {"history": True}}
    result = run(state, ledger)
    assert result["best"]["model"] == "persistence"
