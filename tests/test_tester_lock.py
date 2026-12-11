from aqi.agents.splitter import file_hash
from aqi.agents.tester import run
from aqi.ledger import Ledger


def test_existing_evaluation_marker_blocks_repeat(tmp_path):
    ledger = Ledger("test", runs_dir=tmp_path)
    test_path = ledger.dir / "locked" / "test.parquet"
    test_path.write_bytes(b"locked data")
    (ledger.dir / "locked" / "evaluation_started").write_text("previous")
    result = run({"test_hash": file_hash(test_path)}, ledger)
    assert result["halted"] == "test already evaluated"
    assert test_path.read_bytes() == b"locked data"


def test_existing_predictions_block_legacy_run_repeat(tmp_path):
    ledger = Ledger("test", runs_dir=tmp_path)
    test_path = ledger.dir / "locked" / "test.parquet"
    test_path.write_bytes(b"locked data")
    ledger.artifact("test_predictions.csv").write_text("previous")
    result = run({"test_hash": file_hash(test_path)}, ledger)
    assert result["halted"] == "test already evaluated"


def test_missing_locked_test_file_halts_cleanly(tmp_path):
    ledger = Ledger("test", runs_dir=tmp_path)
    result = run({"test_hash": "expected"}, ledger)
    assert result["halted"] == "test file missing"
    assert ledger.events()[-1]["status"] == "halt"


def test_changed_locked_test_data_halts_without_starting_evaluation(tmp_path):
    ledger = Ledger("test", runs_dir=tmp_path)
    test_path = ledger.dir / "locked" / "test.parquet"
    test_path.write_bytes(b"modified")
    result = run({"test_hash": "original-hash"}, ledger)
    assert result["halted"] == "test hash mismatch"
    assert not (ledger.dir / "locked" / "evaluation_started").exists()
    assert not ledger.artifact("test_predictions.csv").exists()
