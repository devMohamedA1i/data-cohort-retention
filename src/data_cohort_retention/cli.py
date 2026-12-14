"""CLI for data-cohort-retention."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_retention, render_matrix


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-cohort-retention", description="Build cohort retention matrices from events."
    )
    p.add_argument("events", nargs="?", default="-", type=Path)
    p.add_argument("--unit", choices=["day", "week"], default="week")
    p.add_argument(
        "--periods",
        default="0,1,2,3,4,8,12",
        help="comma-separated offsets, e.g. 0,1,7,30 for days",
    )
    p.add_argument("--user", default="user")
    p.add_argument("--ts", default="ts")
    p.add_argument("--format", choices=["text", "json", "csv"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.events) == "-" else args.events.read_text(encoding="utf-8")
        )
        events = [json.loads(line) for line in text.splitlines() if line.strip()]
        periods = tuple(int(x) for x in args.periods.split(",") if x.strip())
        report = build_retention(
            events, unit=args.unit, periods=periods, user_field=args.user, ts_field=args.ts
        )
        if args.format == "json":
            print(json.dumps(report, indent=2))
        elif args.format == "csv":
            sys.stdout.write(render_matrix(report))
        else:
            for row in report["cohorts"]:
                rates = " ".join(
                    f"p{p}={r:.0%}" for p, r in zip(report["periods"], row["rates"], strict=True)
                )
                print(f"{row['cohort']} size={row['size']} {rates}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
