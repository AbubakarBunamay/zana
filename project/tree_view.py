#!/usr/bin/env python3
"""Print a compact, bounded directory tree for project orientation."""
from __future__ import annotations
import argparse
from pathlib import Path
SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build', 'target', '.cache'}
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('path', nargs='?', default='.'); ap.add_argument('--max-depth', type=int, default=3); ap.add_argument('--max-entries', type=int, default=120)
    args = ap.parse_args(); root = Path(args.path).expanduser().resolve()
    if not root.is_dir(): ap.error(f'not a directory: {root}')
    print(root.name + '/')
    shown = 0; limit = max(1, args.max_entries)
    def walk(folder: Path, depth: int, prefix: str) -> None:
        nonlocal shown
        if depth > max(0, args.max_depth) or shown >= limit: return
        try: entries = sorted((p for p in folder.iterdir() if p.name not in SKIP), key=lambda p: (p.is_file(), p.name.casefold()))
        except OSError: return
        for i, p in enumerate(entries):
            if shown >= limit:
                print(prefix + '└── … (entry limit reached)'); return
            last = i == len(entries)-1
            print(prefix + ('└── ' if last else '├── ') + p.name + ('/' if p.is_dir() else ''))
            shown += 1
            if p.is_dir(): walk(p, depth+1, prefix + ('    ' if last else '│   '))
    walk(root, 1, '')
    print(f'\nListed {shown} entries (depth limit {args.max_depth}, entry limit {limit}).')
    return 0
if __name__ == '__main__': raise SystemExit(main())
