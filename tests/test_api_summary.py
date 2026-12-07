import json

from api.server import _summary


def test_summary_supports_persistence_as_the_selected_model(tmp_path):
    events = [{"node": "pipeline", "status": "start", "ts": 1, "summary": "start"},
              {"node": "tester", "status": "info", "ts": 2,
               "results": {"persistence": {"macro_f1": 0.6}}}]
    (tmp_path / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
    result = _summary(tmp_path)
    assert result["test"] == {"model": "persistence", "macro_f1": 0.6, "persistence_f1": 0.6}
