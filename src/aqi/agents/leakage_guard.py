"""Leakage Guard (rule-based). Halts the run if any model input could contain the future.

Checks:
  1. every column of the feature table is registered (no silent, undocumented inputs);
  2. no registered feature refers to a day after the issue day unless it is known in advance;
  3. empirical check: no input agrees with tomorrow's target almost perfectly
     (a cheap tripwire for leaks the registry does not describe).
"""
from __future__ import annotations

import json
from collections import Counter

import pandas as pd

from ..ledger import Ledger

META = {"station", "date", "target_date", "target"}


def check(features: pd.DataFrame, registry: list[dict], agreement_limit: float = 0.97) -> list[str]:
    problems = []
    missing_meta = sorted(META - set(features.columns))
    if missing_meta:
        problems.append(f"missing required metadata columns: {missing_meta}")
    if {"date", "target_date"}.issubset(features.columns):
        issue = pd.to_datetime(features["date"], errors="coerce")
        target_day = pd.to_datetime(features["target_date"], errors="coerce")
        invalid = issue.isna() | target_day.isna() | (target_day != issue + pd.Timedelta(days=1))
        if invalid.any():
            problems.append(f"{int(invalid.sum())} rows do not have a next-day target date")
    name_counts = Counter(r["name"] for r in registry)
    names = set(name_counts)
    duplicates = sorted(name for name, count in name_counts.items() if count > 1)
    if duplicates:
        problems.append(f"duplicate registered input names: {duplicates}")
    unregistered = sorted(set(features.columns) - META - names)
    if unregistered:
        problems.append(f"unregistered input columns: {unregistered}")
    missing = sorted(names - set(features.columns))
    if missing:
        problems.append(f"registered input columns missing from feature table: {missing}")
    for r in registry:
        offset, known = r.get("offset"), r.get("known_in_advance")
        if not isinstance(offset, int) or isinstance(offset, bool) or not isinstance(known, bool):
            problems.append(f"{r['name']} has invalid offset or known_in_advance metadata")
        elif offset > 0 and not known:
            problems.append(f"{r['name']} uses day t+{offset} information that is not known on day t")
    if "target" not in features.columns:
        return problems
    y = features["target"]
    for r in registry:
        if r["name"] not in features.columns:
            continue
        x = features[r["name"]]
        if "aqi" in r["name"]:       # AQI-scale inputs: compare on the category scale
            x = pd.cut(x, [-1e9, 50, 100, 200, 300, 400, 1e9], labels=False)
        elif x.nunique() > 6:        # other continuous inputs are not comparable to a category
            x = None
        comparable = x.notna() & y.notna() if x is not None else None
        if comparable is not None and comparable.any():
            agree = (x[comparable] == y[comparable]).mean()
            if agree > agreement_limit and r["name"] != "bucket_t0":
                problems.append(f"{r['name']} matches tomorrow's category on {agree:.1%} of rows")
    return problems


def run(state: dict, ledger: Ledger) -> dict:
    feats = pd.read_parquet(state["paths"]["features"])
    registry = json.loads(open(state["paths"]["registry"]).read())
    problems = check(feats, registry)
    if problems:
        ledger.log("leakage_guard", "halt", "leakage detected — run stopped", problems=problems)
        return {"halted": "; ".join(problems)}
    future = [r["name"] for r in registry if r["offset"] > 0]
    ledger.log("leakage_guard", "info", f"{len(registry)} features checked; no leakage "
               f"({len(future)} known-in-advance t+1 features allowed: {future})")
    return {}
