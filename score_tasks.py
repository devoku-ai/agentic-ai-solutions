#!/usr/bin/env python3
"""Rank business tasks by how well they suit an agentic AI solution.

Input is a CSV with these columns:
  task, owner, runs_per_month, minutes_per_run,
  rules_clear (1 to 5, 5 = written rules exist),
  tool_access (1 to 5, 5 = clean API, 1 = screens only),
  error_cost  (1 to 5, 5 = a wrong action is expensive)

Usage:
  python score_tasks.py tasks.example.csv
  python score_tasks.py tasks.example.csv --format json
  python score_tasks.py tasks.example.csv --top 5
"""
import argparse
import csv
import json
import sys

WEIGHTS = {"value": 0.35, "fit": 0.30, "access": 0.15, "safety": 0.20}
HOURS_CAP = 40.0  # hours saved per month that earns the full value score


def norm(n):
    """Map a 1 to 5 rating onto 0.0 to 1.0."""
    return (min(max(n, 1), 5) - 1) / 4.0


def score_row(row):
    hours = float(row["runs_per_month"]) * float(row["minutes_per_run"]) / 60.0
    parts = {
        "value": min(hours / HOURS_CAP, 1.0),
        "fit": norm(float(row["rules_clear"])),
        "access": norm(float(row["tool_access"])),
        "safety": 1.0 - norm(float(row["error_cost"])),
    }
    total = 100.0 * sum(WEIGHTS[k] * v for k, v in parts.items())
    err = int(float(row["error_cost"]))
    if total >= 60:
        tier = "pilot now"
    elif total >= 45:
        tier = "pilot with supervisor"
    else:
        tier = "not yet"
    # A costly mistake always needs a person in the loop, whatever the score.
    gate = "human approval before action" if err >= 4 else "log and review"
    return {
        "task": row["task"],
        "owner": row["owner"],
        "hours_saved": round(hours, 1),
        "score": round(total, 1),
        "tier": tier,
        "oversight": gate,
    }


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return [score_row(r) for r in csv.DictReader(fh)]


def to_markdown(rows):
    lines = [
        "| Rank | Task | Owner | Hours saved a month | Score | Tier | Oversight |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(
            f"| {i} | {r['task']} | {r['owner']} | {r['hours_saved']} | "
            f"{r['score']} | {r['tier']} | {r['oversight']} |"
        )
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv_path")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--top", type=int, default=0, help="show only the top N rows")
    args = ap.parse_args(argv)
    rows = sorted(load(args.csv_path), key=lambda r: -r["score"])
    if args.top:
        rows = rows[: args.top]
    print(to_markdown(rows) if args.format == "md" else json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
