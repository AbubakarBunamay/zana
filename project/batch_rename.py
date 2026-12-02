#!/usr/bin/env python3
"""Preview or apply simple, collision-safe renames within one directory."""
from __future__ import annotations
import argparse
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory'); ap.add_argument('--replace', nargs=2, metavar=('OLD','NEW'), help='replace substring in names')
    ap.add_argument('--prefix', default=''); ap.add_argument('--suffix', default=''); ap.add_argument('--apply', action='store_true', help='perform renames; default is preview only')
    args = ap.parse_args(); root = Path(args.directory).expanduser().resolve()
    if not root.is_dir(): ap.error(f'not a directory: {root}')
    changes = []
    for src in sorted(root.iterdir()):
        if not src.is_file(): continue
        name = src.name
        if args.replace:
            old, new = args.replace
            if old not in name: continue
            name = name.replace(old, new)
        else: name = f'{args.prefix}{src.stem}{args.suffix}{src.suffix}'
        dst = src.with_name(name)
        if dst != src: changes.append((src, dst))
    targets = [dst for _, dst in changes]
    if len(set(targets)) != len(targets): ap.error('two inputs map to the same output name; no changes made')
    if any(dst.exists() for _, dst in changes): ap.error('an output already exists; no changes made (existing-name swaps are intentionally refused)')
    if not changes: print('No matching renames.'); return 0
    print(('Applying' if args.apply else 'Preview (no files changed)') + f' {len(changes)} rename(s):')
    for src, dst in changes: print(f'  {src.name} -> {dst.name}')
    if args.apply:
        done = []
        try:
            for src, dst in changes: src.rename(dst); done.append((src, dst))
        except OSError as e:
            # Best-effort rollback of this run's completed renames.
            for src, dst in reversed(done):
                try: dst.rename(src)
                except OSError: pass
            ap.error(f'rename failed; rollback attempted: {e}')
        print('Rename complete.')
    return 0
if __name__ == '__main__': raise SystemExit(main())
