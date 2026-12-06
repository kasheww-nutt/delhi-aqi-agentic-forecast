import hashlib

import pandas as pd
import pytest

from aqi.agents.splitter import assign, file_hash, run

CFG = {"train": ["2022-01-01", "2022-12-31"], "val": ["2023-01-01", "2023-12-31"],
       "test": ["2024-01-01", "2024-12-31"]}


def test_rows_crossing_a_boundary_get_no_split():
    issue = pd.Series(pd.to_datetime(["2022-06-01", "2022-12-31", "2023-12-31", "2024-03-01"]))
    target = issue + pd.Timedelta(days=1)
    a, b = assign(issue, CFG), assign(target, CFG)
    split = a.where(a == b)
    assert split.tolist()[0] == "train"
    assert pd.isna(split[1]) and pd.isna(split[2])   # target falls in the next period
    assert split.tolist()[3] == "test"


def test_overlapping_split_ranges_are_rejected():
    cfg = dict(CFG, val=["2022-12-31", "2023-12-31"])
    with pytest.raises(ValueError, match="ordered and non-overlapping"):
        assign(pd.Series(pd.to_datetime(["2022-12-31"])), cfg)


def test_reversed_split_range_is_rejected():
    cfg = dict(CFG, train=["2022-12-31", "2022-01-01"])
    with pytest.raises(ValueError, match="Invalid date range"):
        assign(pd.Series(pd.to_datetime(["2022-06-01"])), cfg)


def test_file_hash_matches_sha256_across_multiple_chunks(tmp_path):
    content = b"air-quality" * 200_000
    path = tmp_path / "locked.bin"
    path.write_bytes(content)
    assert file_hash(path) == hashlib.sha256(content).hexdigest()


def test_existing_locked_test_file_is_never_overwritten(tmp_path):
    from types import SimpleNamespace
    locked = tmp_path / "locked"
    locked.mkdir()
    test_path = locked / "test.parquet"
    test_path.write_bytes(b"original")
    with pytest.raises(FileExistsError, match="new run ID"):
        run({}, SimpleNamespace(dir=tmp_path))
    assert test_path.read_bytes() == b"original"
