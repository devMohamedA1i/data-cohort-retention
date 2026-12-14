import json

from data_cohort_retention import build_retention
from data_cohort_retention.cli import main

EVENTS = [
    {"user": "a", "ts": "2026-01-05"},
    {"user": "a", "ts": "2026-01-12"},
    {"user": "a", "ts": "2026-01-19"},
    {"user": "b", "ts": "2026-01-06"},
    {"user": "b", "ts": "2026-01-12"},
    {"user": "c", "ts": "2026-01-13"},
    {"user": "c", "ts": "2026-01-20"},
]


def test_weekly_retention():
    report = build_retention(EVENTS, unit="week", periods=(0, 1, 2, 3))
    cohorts = {r["cohort"]: r for r in report["cohorts"]}
    first = cohorts["2026-01-05"]
    assert first["size"] == 2
    assert first["counts"][:2] == [2, 2]
    assert first["rates"][2] == 0.5
    assert cohorts["2026-01-12"]["rates"][1] == 1.0


def test_cli(tmp_path, capsys):
    events = tmp_path / "e.jsonl"
    events.write_text("\n".join(json.dumps(e) for e in EVENTS))
    assert main([str(events), "--format", "csv"]) == 0
    out = capsys.readouterr().out
    assert "2026-01-05,2," in out
