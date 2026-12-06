import pytest

from aqi import graph
from aqi.ledger import Ledger


def test_pipeline_rejects_existing_run_before_writing(monkeypatch, tmp_path):
    old = Ledger("existing", runs_dir=tmp_path)
    old.log("pipeline", "done", "original")
    before = old.path.read_bytes()
    monkeypatch.setattr(graph, "Ledger", lambda run_id: Ledger(run_id, runs_dir=tmp_path))
    with pytest.raises(FileExistsError, match="new run ID"):
        graph.run({}, "existing")
    assert old.path.read_bytes() == before
