#!/usr/bin/env python3
"""Summarize time-series KPIs from a CSV without assuming a business definition."""
from __future__ import annotations

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--date-column", default="date")
    parser.add_argument("--metric-column", default="metric")
    parser.add_argument("--value-column", default="value")
    parser.add_argument("--rolling", type=int, default=7)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    metrics: defaultdict[str, list[tuple[str, float]]] = defaultdict(list)
    invalid = 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.date_column, args.metric_column, args.value_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row in reader:
                try:
                    metrics[(row.get(args.metric_column) or "").strip()].append(((row.get(args.date_column) or "").strip(), float(row.get(args.value_column, ""))))
                except (TypeError, ValueError):
                    invalid += 1
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"KPI report: {source}\nMetrics: {len(metrics)}; invalid rows: {invalid}\n")
    for name, values in sorted(metrics.items()):
        values.sort(key=lambda item: item[0])
        numbers = [value for _, value in values]
        latest = numbers[-1]
        previous = numbers[-2] if len(numbers) > 1 else None
        change = latest - previous if previous is not None else None
        pct = (change / previous * 100) if previous not in (None, 0) else None
        rolling = statistics.mean(numbers[-max(1, args.rolling):])
        print(f"{name or '(blank metric)'}: n={len(numbers)}, min={min(numbers):.4g}, max={max(numbers):.4g}, average={statistics.mean(numbers):.4g}, latest={latest:.4g}, rolling_{max(1, args.rolling)}={rolling:.4g}")
        if change is not None:
            print(f"  latest change: {change:+.4g}" + (f" ({pct:+.2f}%)" if pct is not None else ""))
    print("\nInterpretation requires a metric definition, denominator, time window, and data-quality review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
