#!/usr/bin/env python3
"""Profile a CSV's shape, missing values, and small sample (stdlib only)."""
from __future__ import annotations
import argparse, csv
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('file'); ap.add_argument('--sample', type=int, default=3)
    args = ap.parse_args(); p = Path(args.file).expanduser()
    try:
        with p.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f); fields = reader.fieldnames or []
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as e: ap.error(str(e))
    print(f'{p}: {len(rows):,} data rows, {len(fields)} columns')
    for col in fields:
        vals = [r.get(col, '') or '' for r in rows]
        missing = sum(not v.strip() for v in vals)
        unique = len(set(vals))
        examples = list(dict.fromkeys(v for v in vals if v))[:max(0,args.sample)]
        # Samples may contain private data; this is a local-only report.
        print(f'\n{col}: missing={missing:,}, distinct={unique:,}, examples={examples!r}')
    return 0
if __name__ == '__main__': raise SystemExit(main())
