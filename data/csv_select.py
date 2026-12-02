#!/usr/bin/env python3
"""Stream selected CSV columns and rows to stdout without modifying the input."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--columns", help="comma-separated column names; default keeps all columns")
    parser.add_argument("--where", help="optional exact filter in the form column=value")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    try:
        handle = source.open(encoding="utf-8-sig", newline="")
    except OSError as exc:
        parser.error(str(exc))
    with handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        selected = [field.strip() for field in args.columns.split(",")] if args.columns else fields
        missing = [field for field in selected if field not in fields]
        if missing:
            parser.error("unknown column(s): " + ", ".join(missing))
        filter_column = filter_value = None
        if args.where:
            if "=" not in args.where:
                parser.error("--where must be column=value")
            filter_column, filter_value = args.where.split("=", 1)
            if filter_column not in fields:
                parser.error(f"unknown filter column: {filter_column}")
        writer = csv.DictWriter(sys.stdout, fieldnames=selected, extrasaction="ignore")
        writer.writeheader()
        emitted = 0
        for row in reader:
            if filter_column and row.get(filter_column, "") != filter_value:
                continue
            writer.writerow({field: row.get(field, "") for field in selected})
            emitted += 1
            if emitted >= max(1, args.limit):
                break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
