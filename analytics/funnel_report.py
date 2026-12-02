#!/usr/bin/env python3
"""Calculate unique-user funnel counts from an event CSV."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--steps", required=True, help="ordered comma-separated steps, e.g. visit,signup,activate,pay")
    parser.add_argument("--user-column", default="user_id")
    parser.add_argument("--step-column", default="step")
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    steps = [step.strip() for step in args.steps.split(",") if step.strip()]
    if not source.is_file() or not steps:
        parser.error("provide a CSV file and at least one step")
    users: dict[str, set[str]] = {step: set() for step in steps}
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.user_column, args.step_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row in reader:
                user = (row.get(args.user_column) or "").strip()
                step = (row.get(args.step_column) or "").strip()
                if user and step in users:
                    users[step].add(user)
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    baseline = len(users[steps[0]])
    print(f"Funnel: {source}\nBaseline users at {steps[0]}: {baseline}\n")
    previous = None
    for step in steps:
        count = len(users[step])
        from_previous = count / previous * 100 if previous else (100.0 if count else 0.0)
        overall = count / baseline * 100 if baseline else 0.0
        print(f"{step}: users={count:,}, from_previous={from_previous:.2f}%, from_baseline={overall:.2f}%")
        previous = count
    print("\nCaveat: this counts users who generated each event, not necessarily an ordered journey; add timestamps/order logic when that distinction matters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
