#!/usr/bin/env python3
"""Find byte-identical files by SHA-256; read-only and skips common generated dirs."""
from __future__ import annotations
import argparse, hashlib
from collections import defaultdict
from pathlib import Path
SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build', 'target', '.cache', 'cache', 'caches', '.pytest_cache', 'coverage'}
def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('path', nargs='?', default='.'); ap.add_argument('--min-bytes', type=int, default=1); ap.add_argument('--max-paths-per-group', type=int, default=10); ap.add_argument('--max-files', type=int, default=5000); ap.add_argument('--max-groups', type=int, default=30)
    args = ap.parse_args(); root = Path(args.path).expanduser().resolve()
    if not root.is_dir(): ap.error(f'not a directory: {root}')
    by_size = defaultdict(list); scanned = 0; truncated = False
    for p in root.rglob('*'):
        if any(part in SKIP for part in p.relative_to(root).parts): continue
        try:
            if p.is_file():
                scanned += 1
                if p.stat().st_size >= args.min_bytes: by_size[p.stat().st_size].append(p)
                if scanned >= max(1, args.max_files): truncated = True; break
        except OSError: continue
    by_hash = defaultdict(list)
    for size, paths in by_size.items():
        if len(paths) < 2: continue
        for p in paths:
            try: by_hash[(size, digest(p))].append(p)
            except OSError: continue
    groups = [ps for ps in by_hash.values() if len(ps) > 1]
    if not groups:
        print('No duplicate files found.')
        if truncated: print(f'Scan stopped at --max-files={args.max_files}; results may be incomplete.')
        return 0
    for i, group in enumerate(groups[:max(1,args.max_groups)], 1):
        print(f'\nGroup {i} ({group[0].stat().st_size:,} bytes; identical content):')
        for p in group[:max(1, args.max_paths_per_group)]: print(f'  {p}')
        if len(group) > args.max_paths_per_group: print(f'  ... and {len(group)-args.max_paths_per_group} more')
    if len(groups) > args.max_groups: print(f'\n... and {len(groups)-args.max_groups} duplicate group(s) omitted')
    if truncated: print(f'\nScan stopped at --max-files={args.max_files}; results may be incomplete.')
    print('\nNo files were changed or deleted.')
    return 0
if __name__ == '__main__': raise SystemExit(main())
