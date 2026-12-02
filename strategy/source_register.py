#!/usr/bin/env python3
"""Audit a CSV evidence register for missing provenance, dates, and confidence."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-results", type=int, default=100)
    parser.add_argument("--stale-days", type=int, default=730)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    required = {"claim", "source"}
    findings: list[str] = []
    rows = 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row_number, row in enumerate(reader, 2):
                rows += 1
                if not (row.get("claim") or "").strip(): findings.append(f"row {row_number}: missing claim")
                if not (row.get("source") or "").strip(): findings.append(f"row {row_number}: missing source")
                if not (row.get("confidence") or "").strip(): findings.append(f"row {row_number}: missing confidence")
                raw_date = (row.get("date") or "").strip()
                if not raw_date:
                    findings.append(f"row {row_number}: missing date")
                else:
                    try:
                        age = (date.today() - date.fromisoformat(raw_date)).days
                        if age > args.stale_days: findings.append(f"row {row_number}: source date is {age} days old")
                    except ValueError:
                        findings.append(f"row {row_number}: invalid ISO date {raw_date!r}")
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    for finding in findings[: max(1, args.max_results)]:
        print(finding)
    if len(findings) > args.max_results:
        print(f"... {len(findings) - args.max_results} additional finding(s) omitted")
    print(f"\nAudited {rows} evidence row(s); findings: {len(findings)}.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
