# data-cohort-retention

Generates triangular user retention matrices (day or week cohorts with arbitrary offsets like D1/D7/D30 or W1–W12) from event logs. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

Retention analysis answers whether new users stick around. This builder groups users by first-seen week (Monday-aligned) or day and reports count and rate at each offset period.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Build a weekly matrix (default):

```bash
data-cohort-retention events.jsonl
```

3. Day cohorts D0/D1/D7/D30 as CSV:

```bash
data-cohort-retention events.jsonl --unit day --periods 0,1,7,30 --format csv
```

## Architecture

A user's cohort is their first event period; later activity maps to offsets within that cohort. Rates divide by cohort size. Epoch or ISO-date timestamps both work.

## Usage

```python
from data_cohort_retention import build_retention

report = build_retention(events, unit="week")
print(report["cohorts"][0]["rates"])
```

CLI flags: positional `events` (or `-`), `--unit {day,week}`, `--periods LIST`, `--user`, `--ts`, and `--format {text,json,csv}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
