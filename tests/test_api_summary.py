import json

from api.server import _summary


def test_summary_supports_persistence_as_the_selected_model(tmp_path):
    events = [{"node": "pipeline", "status": "start", "ts": 1, "summary": "start"},
              {"node": "tester", "status": "info", "ts": 2,
               "results": {"persistence": {"macro_f1": 0.6}}}]
    (tmp_path / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
    result = _summary(tmp_path)
    assert result["test"] == {"model": "persistence", "macro_f1": 0.6, "persistence_f1": 0.6}


def test_text_artifact_must_stay_in_run_artifact_directory(tmp_path, monkeypatch):
    import pytest
    from fastapi import HTTPException
    from api import server
    run = tmp_path / "run"
    (run / "artifacts").mkdir(parents=True)
    (run / "artifacts" / "report.md").write_text("ok", encoding="utf-8")
    (run / "secret.md").write_text("private", encoding="utf-8")
    monkeypatch.setattr(server, "_run_dir", lambda _: run)
    assert server.text("r", "report.md")["content"] == "ok"
    with pytest.raises(HTTPException) as exc:
        server.text("r", "../secret.md")
    assert exc.value.status_code == 404
