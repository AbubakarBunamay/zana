#!/usr/bin/env python3
"""Score options from a CSV with option, criterion, score, and optional weight columns."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def number(value: str, label: str) -> float:
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"{label} must be numeric, got {value!r}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--option-column", default="option")
    parser.add_argument("--criterion-column", default="criterion")
    parser.add_argument("--score-column", default="score")
    parser.add_argument("--weight-column", default="weight")
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    totals: defaultdict[str, float] = defaultdict(float)
    weights: defaultdict[str, float] = defaultdict(float)
    criteria: set[str] = set()
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.option_column, args.criterion_column, args.score_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row_number, row in enumerate(reader, 2):
                option = (row.get(args.option_column) or "").strip()
                criterion = (row.get(args.criterion_column) or "").strip()
                if not option or not criterion:
                    continue
                try:
                    score = number(row.get(args.score_column, ""), f"row {row_number} score")
                    weight = number(row.get(args.weight_column, "1") or "1", f"row {row_number} weight")
                except ValueError as exc:
                    parser.error(str(exc))
                totals[option] += score * weight
                weights[option] += weight
                criteria.add(criterion)
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"Decision matrix: {source}\nCriteria: {len(criteria)}\n")
    for option, total in sorted(totals.items(), key=lambda item: (-item[1], item[0])):
        normalized = total / weights[option] if weights[option] else 0
        print(f"{option}: weighted_total={total:.3f}, normalized_score={normalized:.3f}, weight={weights[option]:.3f}")
    print("\nInterpretation: scores and weights are decision inputs, not objective truth; record assumptions and sensitivity checks separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
