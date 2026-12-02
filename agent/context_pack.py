#!/usr/bin/env python3
"""Assemble explicitly selected text files into a bounded, secret-aware context bundle."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

SECRET_PATH_PARTS = {'.env', 'secrets', 'credentials', 'private_keys'}
SECRET_SUFFIXES = {'.pem', '.key', '.p12', '.pfx'}
# Conservative redaction for common credential assignments and recognizable token prefixes.
PATTERNS = [
    re.compile(r'(?im)(\b(?:[A-Za-z0-9_-]*api[_-]?key|[A-Za-z0-9_-]*access[_-]?token|[A-Za-z0-9_-]*secret|[A-Za-z0-9_-]*password)\b\s*[:=]\s*)([\"\']?)[^\s\"\',;}]+'),
    re.compile(r'\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b'),
]

def safe_file(p: Path) -> bool:
    low = p.name.lower()
    return not (p.suffix.lower() in SECRET_SUFFIXES or low in {'.env', '.env.local', '.env.production'} or any(x in p.parts for x in SECRET_PATH_PARTS))

def redact(text: str) -> str:
    text = PATTERNS[0].sub(lambda m: m.group(1) + m.group(2) + '[REDACTED]', text)
    return PATTERNS[1].sub('[REDACTED_TOKEN]', text)

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='+', help='explicit file paths to include')
    ap.add_argument('--max-chars', type=int, default=40000, help='total output text limit (default: 40000)')
    ap.add_argument('-o', '--output', help='optional output file; otherwise print to stdout')
    args = ap.parse_args()
    budget = max(0, args.max_chars)
    chunks = []
    for raw in args.files:
        p = Path(raw).expanduser().resolve()
        if not p.is_file() or not safe_file(p):
            print(f'Skipped unsafe or missing path: {p}', file=sys.stderr)
            continue
        try:
            text = p.read_text(encoding='utf-8')
        except (UnicodeError, OSError):
            print(f'Skipped unreadable/non-UTF-8 file: {p}', file=sys.stderr)
            continue
        section = f'\n--- FILE: {p} ---\n{redact(text)}\n'
        if len(section) > budget:
            marker = '\n[TRUNCATED]\n'
            section = section[:max(0, budget - len(marker))] + marker[:min(len(marker), budget)]
        chunks.append(section)
        budget -= len(section)
        if budget <= 0:
            break
    result = ''.join(chunks)
    if args.output:
        out = Path(args.output).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(result, encoding='utf-8')
        print(f'Wrote {len(result)} characters to {out}')
    else:
        print(result, end='')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
