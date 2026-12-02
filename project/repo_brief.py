#!/usr/bin/env python3
"""Print a compact, read-only project brief for AI-assisted work."""
from __future__ import annotations
import argparse
import subprocess
from pathlib import Path

SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build', 'target', '.idea'}
GUIDES = {'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'README.md', 'pyproject.toml', 'package.json', 'Cargo.toml', 'go.mod'}

def run(root: Path, *args: str) -> str:
    try:
        p = subprocess.run(args, cwd=root, text=True, capture_output=True, timeout=8)
        return p.stdout.strip() if p.returncode == 0 else ''
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ''

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path', nargs='?', default='.', help='project directory (default: current directory)')
    ap.add_argument('--max-files', type=int, default=100, help='maximum listed files (default: 100)')
    args = ap.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        ap.error(f'not a directory: {root}')
    print(f'# Project brief: {root.name}\nPath: {root}')
    branch = run(root, 'git', 'branch', '--show-current')
    status = run(root, 'git', 'status', '--short')
    if branch or (root / '.git').exists():
        print(f'\n## Git\nBranch: {branch or "(unknown)"}\nWorking tree: {"clean" if not status else "has changes"}')
        if status:
            print(status[:5000])
    guides = sorted(p.name for p in root.iterdir() if p.is_file() and p.name in GUIDES)
    if guides:
        print('\n## Root guidance / manifests\n' + '\n'.join(f'- {n}' for n in guides))
    print('\n## File inventory (bounded)')
    found = []
    for p in root.rglob('*'):
        if any(part in SKIP for part in p.relative_to(root).parts):
            continue
        if p.is_file():
            found.append(p.relative_to(root).as_posix())
            if len(found) >= max(1, args.max_files):
                break
    print('\n'.join(f'- {f}' for f in found) if found else '(no files found)')
    print(f'\nListed {len(found)} file(s); inventory is intentionally bounded.')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
