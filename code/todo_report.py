#!/usr/bin/env python3
"""Report TODO, FIXME, HACK, and XXX markers in project text files."""
from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".cache"}
TEXT_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml", ".toml", ".md", ".txt", ".sh", ".sql", ".go", ".rs", ".java", ".kt", ".swift", ".c", ".h", ".cpp", ".cs", ".rb", ".php", ".html", ".css"}
MARKER = re.compile(r"\b(TODO|FIXME|HACK|XXX|NOTE)\b", re.IGNORECASE)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-results", type=int, default=200)
    parser.add_argument("--include-notes", action="store_true", help="include NOTE markers")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")
    paths = [root] if root.is_file() else root.rglob("*")
    counts: Counter[str] = Counter()
    shown = 0
    for path in paths:
        if not path.is_file() or (path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {"Dockerfile", "Makefile"}):
            continue
        if any(part in SKIP for part in path.parts):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, 1):
            match = MARKER.search(line)
            if not match or (match.group(1).upper() == "NOTE" and not args.include_notes):
                continue
            marker = match.group(1).upper()
            counts[marker] += 1
            if shown < max(1, args.max_results):
                print(f"{path}:{number}: {marker}: {line.strip()[:300]}")
                shown += 1
    total = sum(counts.values())
    if total > shown:
        print(f"... {total - shown} additional marker(s) omitted")
    print("\nCounts: " + (", ".join(f"{key}={value}" for key, value in sorted(counts.items())) or "none"))
    print(f"Total markers: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
