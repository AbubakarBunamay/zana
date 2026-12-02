#!/usr/bin/env python3
"""Check relative file links in Markdown without making network requests."""
from __future__ import annotations
import argparse, re
from pathlib import Path
from urllib.parse import unquote, urlsplit
LINK = re.compile(r'!?\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)')

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('path', nargs='?', default='.'); ap.add_argument('--max-results', type=int, default=100); ap.add_argument('--max-files', type=int, default=2000)
    args = ap.parse_args(); root = Path(args.path).expanduser().resolve()
    files = [root] if root.is_file() else []
    truncated = False
    if root.is_dir():
        for p in root.rglob('*.md'):
            if any(part in {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.cache', 'dist', 'build'} for part in p.relative_to(root).parts): continue
            files.append(p)
            if len(files) >= max(1, args.max_files): truncated = True; break
    if not files: ap.error(f'no Markdown files or invalid path: {root}')
    missing = 0; checked = 0
    for md in files:
        try: text = md.read_text(encoding='utf-8')
        except (OSError, UnicodeError): continue
        for line_no, line in enumerate(text.splitlines(), 1):
            for m in LINK.finditer(line):
                target = unquote(m.group(1) or m.group(2) or '').strip()
                if not target or target.startswith('#'): continue
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or target.startswith('//'): continue
                path_part = parts.path
                if not path_part: continue
                checked += 1; dest = (md.parent / path_part).resolve()
                if not dest.exists():
                    missing += 1
                    if missing <= max(1,args.max_results): print(f'{md}:{line_no}: missing {path_part}')
    if missing > args.max_results: print(f'... {missing-args.max_results} additional missing link(s) omitted')
    if truncated: print(f'Scan stopped at --max-files={args.max_files}; results may be incomplete.')
    print(f'Checked {checked} relative file link(s); missing: {missing}. (Fragment anchors are not validated.)')
    return 1 if missing else 0
if __name__ == '__main__': raise SystemExit(main())
