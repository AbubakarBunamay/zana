#!/usr/bin/env python3
"""Profile newline-delimited JSON while streaming and avoiding sample values by default."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def value_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--top-keys", type=int, default=30)
    parser.add_argument("--max-errors", type=int, default=20)
    parser.add_argument("--show-examples", action="store_true", help="show up to three values per key; review for private data")
    args = parser.parse_args()
    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        parser.error(f"not a file: {path}")
    rows = 0
    invalid = 0
    keys: Counter[str] = Counter()
    types: dict[str, Counter[str]] = {}
    examples: dict[str, list[str]] = {}
    try:
        handle = path.open(encoding="utf-8-sig")
    except OSError as exc:
        parser.error(str(exc))
    with handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                invalid += 1
                if invalid <= max(0, args.max_errors):
                    print(f"line {line_number}: invalid JSON: {exc.msg}")
                continue
            rows += 1
            if not isinstance(record, dict):
                keys["<non-object record>"] += 1
                continue
            for key, value in record.items():
                keys[key] += 1
                types.setdefault(key, Counter())[value_type(value)] += 1
                if args.show_examples and len(examples.setdefault(key, [])) < 3:
                    examples[key].append(repr(value)[:120])
    print(f"{path}: {rows:,} valid record(s), {invalid:,} invalid line(s)")
    if keys:
        print("\nKeys:")
        for key, count in keys.most_common(max(1, args.top_keys)):
            type_summary = ", ".join(f"{name}={number}" for name, number in types.get(key, {}).most_common())
            presence = f"{count / rows:.1%}" if rows else "n/a"
            line = f"  {key}: present={count:,} ({presence}), types={type_summary or 'n/a'}"
            if args.show_examples and key in examples:
                line += ", examples=" + "; ".join(examples[key])
            print(line)
        if len(keys) > args.top_keys:
            print(f"  ... {len(keys) - args.top_keys} additional key(s) omitted")
    return 1 if invalid else 0


if __name__ == "__main__":
    raise SystemExit(main())
