#!/usr/bin/env python3
"""Calculate simple monthly cohort retention from user activity rows."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path


def month_number(value: str) -> int:
    parsed = date.fromisoformat(value[:10])
    return parsed.year * 12 + parsed.month


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--user-column", default="user_id")
    parser.add_argument("--cohort-column", default="cohort")
    parser.add_argument("--activity-column", default="activity_date")
    parser.add_argument("--max-months", type=int, default=12)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    users: dict[str, set[int]] = defaultdict(set)
    cohorts: dict[str, int] = {}
    invalid = 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.user_column, args.cohort_column, args.activity_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row in reader:
                user = (row.get(args.user_column) or "").strip()
                cohort = (row.get(args.cohort_column) or "").strip()
                activity = (row.get(args.activity_column) or "").strip()
                if not user or not cohort or not activity:
                    invalid += 1
                    continue
                try:
                    cohort_month = month_number(cohort)
                    users[cohort].add(user)
                    cohorts[user] = cohort_month
                    users[f"__activity__{user}"].add(month_number(activity))
                except ValueError:
                    invalid += 1
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"Cohort retention: {source}\nInvalid rows: {invalid}\n")
    for cohort, cohort_users in sorted((key, value) for key, value in users.items() if not key.startswith("__activity__")):
        denominator = len(cohort_users)
        values = []
        start = month_number(cohort)
        for offset in range(max(1, args.max_months)):
            retained = sum(start + offset in users.get(f"__activity__{user}", set()) for user in cohort_users)
            values.append(f"m{offset}={retained}/{denominator} ({retained / denominator * 100:.1f}%)" if denominator else f"m{offset}=0/0")
        print(f"{cohort}: " + ", ".join(values))
    print("\nCaveat: cohort and activity definitions determine the result; this does not distinguish active event quality or account-level vs user-level retention.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
