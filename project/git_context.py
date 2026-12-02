#!/usr/bin/env python3
"""Print bounded Git status, changed paths, and diff stats for review/context."""
from __future__ import annotations
import argparse
import subprocess
from pathlib import Path

def git(root: Path, *args: str) -> str:
    p = subprocess.run(['git', *args], cwd=root, text=True, capture_output=True, timeout=15)
    if p.returncode: raise RuntimeError(p.stderr.strip() or 'git command failed')
    return p.stdout.strip()

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path', nargs='?', default='.')
    ap.add_argument('--base', default=None, help='optional comparison ref, e.g. main')
    ap.add_argument('--max-diff-lines', type=int, default=250)
    args = ap.parse_args(); root = Path(args.path).expanduser().resolve()
    try:
        branch = git(root, 'branch', '--show-current')
        status = git(root, 'status', '--short')
        stat_args = ['diff', '--stat'] + ([args.base] if args.base else [])
        diff_args = ['diff', '--no-ext-diff', '--unified=2'] + ([args.base] if args.base else [])
        stat = git(root, *stat_args)
        diff = git(root, *diff_args)
    except (RuntimeError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        ap.error(str(e))
    print(f'Branch: {branch or "(detached HEAD)"}\nStatus:\n{status or "clean"}')
    print('\nDiff summary:\n' + (stat or '(no unstaged diff)'))
    if diff:
        lines = diff.splitlines(); limit = max(1, args.max_diff_lines)
        print('\nDiff (unstaged only):\n' + '\n'.join(lines[:limit]))
        if len(lines) > limit: print(f'\n[Truncated {len(lines)-limit} diff lines]')
    print('\nNote: staged changes are shown in status, not included in this unstaged diff.')
    return 0
if __name__ == '__main__': raise SystemExit(main())
