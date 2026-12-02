#!/usr/bin/env python3
"""Compare two experiment groups with descriptive statistics and an approximate interval."""
from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--group-column", default="group")
    parser.add_argument("--metric-column", default="metric")
    parser.add_argument("--control", default="control")
    parser.add_argument("--treatment", default="treatment")
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    groups: defaultdict[str, list[float]] = defaultdict(list)
    invalid = 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {args.group_column, args.metric_column}
            missing = required - set(reader.fieldnames or [])
            if missing:
                parser.error("missing column(s): " + ", ".join(sorted(missing)))
            for row in reader:
                group = (row.get(args.group_column) or "").strip()
                if group not in {args.control, args.treatment}:
                    continue
                try:
                    groups[group].append(float(row.get(args.metric_column, "")))
                except (TypeError, ValueError):
                    invalid += 1
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(str(exc))
    control = groups[args.control]
    treatment = groups[args.treatment]
    if not control or not treatment:
        parser.error(f"both groups need numeric observations: {args.control}={len(control)}, {args.treatment}={len(treatment)}")
    control_mean = statistics.mean(control)
    treatment_mean = statistics.mean(treatment)
    difference = treatment_mean - control_mean
    lift = difference / control_mean * 100 if control_mean else None
    control_var = statistics.variance(control) / len(control) if len(control) > 1 else 0.0
    treatment_var = statistics.variance(treatment) / len(treatment) if len(treatment) > 1 else 0.0
    margin = 1.96 * math.sqrt(control_var + treatment_var)
    print(f"Experiment: {source}\nControl: {args.control} (n={len(control)}, mean={control_mean:.6g})\nTreatment: {args.treatment} (n={len(treatment)}, mean={treatment_mean:.6g})")
    print(f"Difference: {difference:+.6g}" + (f"; relative lift: {lift:+.2f}%" if lift is not None else "; relative lift: undefined because control mean is zero"))
    print(f"Approximate 95% interval for difference: [{difference - margin:.6g}, {difference + margin:.6g}]")
    print(f"Invalid numeric rows: {invalid}\n\nThis is descriptive, not a complete significance test; check randomization, exposure, power, repeated users, and metric skew before deciding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
