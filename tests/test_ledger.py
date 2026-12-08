import pytest

from aqi.ledger import Ledger, read_events


def test_live_reader_ignores_only_incomplete_final_record(tmp_path):
    path = tmp_path / "ledger.jsonl"
    path.write_text('{"node":"one"}\n{"node":', encoding="utf-8")
    assert read_events(path) == [{"node": "one"}]
    path.write_text('{"node":"one"}\n{"node":"two"}', encoding="utf-8")
    assert [e["node"] for e in read_events(path)] == ["one", "two"]


def test_invalid_complete_record_is_not_silently_discarded(tmp_path):
    path = tmp_path / "ledger.jsonl"
    path.write_text('{broken}\n', encoding="utf-8")
    with pytest.raises(ValueError):
        read_events(path)


@pytest.mark.parametrize("run_id", ["..", "../escape", "nested/run", "nested\\run"])
def test_run_id_cannot_escape_or_nest_the_runs_directory(tmp_path, run_id):
    with pytest.raises(ValueError, match="single directory name"):
        Ledger(run_id, runs_dir=tmp_path)


def test_valid_run_id_creates_ledger_directory(tmp_path):
    ledger = Ledger("experiment-1", runs_dir=tmp_path)
    assert ledger.dir == tmp_path / "experiment-1"
