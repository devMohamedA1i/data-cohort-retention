"""Cohort retention matrices from event logs."""

from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime


def _to_date(ts):
    if isinstance(ts, (int, float)):
        return datetime.fromtimestamp(float(ts), tz=UTC).date()
    return datetime.fromisoformat(str(ts)[:10]).date()


def build_retention(
    events, unit="week", periods=(0, 1, 2, 3, 4, 8, 12), user_field="user", ts_field="ts"
):
    if unit not in {"day", "week"}:
        raise ValueError("unit must be 'day' or 'week'")
    first_seen = {}
    active = defaultdict(set)
    for event in events or []:
        user = str(event.get(user_field, ""))
        if not user or ts_field not in event:
            continue
        day = _to_date(event[ts_field])
        if user not in first_seen or day < first_seen[user]:
            first_seen[user] = day
        active[user].add(day)
    cohorts = {}
    for user, start in first_seen.items():
        if unit == "week":
            cohort_start = start.fromordinal(start.toordinal() - start.weekday())
        else:
            cohort_start = start
        row = cohorts.setdefault(
            cohort_start.isoformat(), {"size": 0, "matrix": {p: set() for p in periods}}
        )
        row["size"] += 1
        for day in active[user]:
            offset = (day - cohort_start).days // 7 if unit == "week" else (day - cohort_start).days
            if offset in periods:
                row["matrix"][offset].add(user)
    matrix = []
    for cohort in sorted(cohorts):
        entry = cohorts[cohort]
        counts = [len(entry["matrix"][p]) for p in periods]
        rates = [round(c / entry["size"], 4) if entry["size"] else 0.0 for c in counts]
        matrix.append(
            {
                "cohort": cohort,
                "size": entry["size"],
                "periods": list(periods),
                "counts": counts,
                "rates": rates,
            }
        )
    return {"unit": unit, "periods": list(periods), "cohorts": matrix}


def render_matrix(report):
    lines = ["cohort,size," + ",".join(f"p{p}" for p in report["periods"])]
    for row in report["cohorts"]:
        cells = ",".join(f"{r:.2f}" for r in row["rates"])
        lines.append(f"{row['cohort']},{row['size']},{cells}")
    return "\n".join(lines) + "\n"
