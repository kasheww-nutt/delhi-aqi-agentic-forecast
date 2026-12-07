import pytest

from aqi.ledger import read_events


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
