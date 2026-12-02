#!/usr/bin/env python3
"""Rank risks from a CSV using probability multiplied by impact."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-results", type=int, default=100)
    parser.add_argument("--probability-column", default="probability")
    parser.add_argument("--impact-column", default="impact")
    parser.add_argument("--risk-column", default="risk")
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    rows: list[tuple[float, str, str]] = []
    invalid = 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.risk_column, args.probability_column, args.impact_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row in reader:
                try:
                    probability = float(row.get(args.probability_column, ""))
                    impact = float(row.get(args.impact_column, ""))
                except (TypeError, ValueError):
                    invalid += 1
                    continue
                rows.append((probability * impact, (row.get(args.risk_column) or "(unnamed risk)").strip(), (row.get("owner") or "unassigned").strip()))
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    for score, risk, owner in sorted(rows, reverse=True)[: max(1, args.max_results)]:
        print(f"{score:>10.3f}  owner={owner:<18} {risk}")
    print(f"\nRisks ranked: {len(rows)}; invalid rows: {invalid}. Score is a prioritization aid, not a probability forecast.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
