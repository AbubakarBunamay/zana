#!/usr/bin/env python3
"""Validate JSON and optionally pretty-print it (writes only with --output)."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('input'); ap.add_argument('-o', '--output'); ap.add_argument('--compact', action='store_true')
    args = ap.parse_args(); src = Path(args.input).expanduser()
    try:
        with src.open(encoding='utf-8') as f: obj = json.load(f)
    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        ap.error(f'invalid/unreadable JSON: {e}')
    text = json.dumps(obj, ensure_ascii=False, indent=None if args.compact else 2, separators=(',', ':') if args.compact else None) + '\n'
    if args.output:
        out = Path(args.output).expanduser().resolve()
        if out == src.resolve(): ap.error('refusing to overwrite input; choose a different --output path')
        out.parent.mkdir(parents=True, exist_ok=True); out.write_text(text, encoding='utf-8'); print(f'Valid JSON; wrote {len(text)} characters to {out}')
    else: print(f'Valid JSON ({len(text)} formatted characters).')
    return 0
if __name__ == '__main__': raise SystemExit(main())
