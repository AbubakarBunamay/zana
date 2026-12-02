#!/usr/bin/env python3
"""Print SHA-256 hashes for files or a bounded directory manifest."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".cache"}


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--max-files", type=int, default=5_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if root.is_file():
        paths = [root]
        base = root.parent
    elif root.is_dir():
        paths = [path for path in sorted(root.rglob("*")) if path.is_file() and not any(part in SKIP for part in path.relative_to(root).parts)][: max(1, args.max_files)]
        base = root
    else:
        parser.error(f"path does not exist: {root}")
    for path in paths:
        try:
            print(f"{digest(path)}  {path.relative_to(base).as_posix()}")
        except OSError as exc:
            print(f"{path}: ERROR: {exc}")
    if root.is_dir() and len(paths) >= max(1, args.max_files):
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
