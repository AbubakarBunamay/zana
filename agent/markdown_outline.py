#!/usr/bin/env python3
"""Print a compact heading outline for one Markdown file or a project."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def markdown_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() == ".md" else []
    return [candidate for candidate in sorted(path.rglob("*.md")) if not any(part in SKIP for part in candidate.relative_to(path).parts)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=100)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")
    files = markdown_files(root)[: max(1, args.max_files)]
    if not files:
        parser.error("no Markdown files found")
    base = root if root.is_dir() else root.parent
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            print(f"{path}: ERROR: {exc}")
            continue
        print(f"\n{path.relative_to(base).as_posix()}")
        found = False
        for number, line in enumerate(lines, 1):
            match = HEADING.match(line)
            if match:
                found = True
                print(f"{'  ' * (len(match.group(1)) - 1)}- {match.group(2)} (line {number})")
        if not found:
            print("  (no headings)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
