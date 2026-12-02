#!/usr/bin/env python3
"""Search project text files and print compact matching lines with line numbers."""
from __future__ import annotations
import argparse
from pathlib import Path

SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build', 'target'}
TEXT_EXTS = {'.py', '.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs', '.html', '.css', '.scss', '.json', '.yaml', '.yml', '.toml', '.md', '.txt', '.sh', '.sql', '.go', '.rs', '.java', '.kt', '.swift', '.c', '.h', '.cpp', '.cs', '.rb', '.php', '.xml', '.ini', '.cfg'}
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('query')
    ap.add_argument('path', nargs='?', default='.')
    ap.add_argument('--ignore-case', '-i', action='store_true')
    ap.add_argument('--max-results', type=int, default=50)
    args = ap.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists(): ap.error(f'path does not exist: {root}')
    needle = args.query.casefold() if args.ignore_case else args.query
    count = 0
    paths = [root] if root.is_file() else root.rglob('*')
    for p in paths:
        if not p.is_file() or (p.suffix.lower() not in TEXT_EXTS and p.name not in {'Dockerfile', 'Makefile', 'AGENTS.md'}):
            continue
        if any(part in SKIP for part in p.parts): continue
        try:
            with p.open(encoding='utf-8', errors='replace') as f:
                for n, line in enumerate(f, 1):
                    hay = line.casefold() if args.ignore_case else line
                    if needle in hay:
                        print(f'{p}:{n}: {line.rstrip()[:300]}')
                        count += 1
                        if count >= max(1, args.max_results):
                            print(f'\nStopped at --max-results={args.max_results}.')
                            return 0
        except OSError:
            continue
    print(f'\n{count} match(es).')
    return 0
if __name__ == '__main__': raise SystemExit(main())
