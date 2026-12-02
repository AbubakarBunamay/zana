#!/usr/bin/env python3
"""Summarize file counts, extensions, and largest files without reading contents."""
from __future__ import annotations
import argparse
from collections import Counter
from pathlib import Path
SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build', 'target'}
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('path', nargs='?', default='.'); ap.add_argument('--top', type=int, default=20); ap.add_argument('--max-files', type=int, default=5000)
    args = ap.parse_args(); root = Path(args.path).expanduser().resolve()
    if not root.is_dir(): ap.error(f'not a directory: {root}')
    counts, sizes, total = Counter(), [], 0; scanned = 0; truncated = False
    for p in root.rglob('*'):
        if any(part in SKIP for part in p.relative_to(root).parts): continue
        try:
            if p.is_file():
                size = p.stat().st_size; total += size; counts[p.suffix.lower() or '[no extension]'] += 1; sizes.append((size, p.relative_to(root)))
                scanned += 1
                if scanned >= max(1, args.max_files): truncated = True; break
        except OSError: continue
    print(f'{root}\nFiles: {sum(counts.values()):,} | Total size: {total:,} bytes')
    if truncated: print(f'Scan stopped at --max-files={args.max_files}; totals may be incomplete.')
    print('\nCounts by extension:')
    for ext, n in counts.most_common(): print(f'  {ext}: {n}')
    print('\nLargest files:')
    for size, rel in sorted(sizes, reverse=True)[:max(1, args.top)]: print(f'  {size:>12,}  {rel}')
    return 0
if __name__ == '__main__': raise SystemExit(main())
