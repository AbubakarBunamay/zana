#!/usr/bin/env python3
"""Parse Python files for syntax errors without importing or modifying them."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if root.is_file() and root.suffix == ".py":
        files = [root]
        base = root.parent
    elif root.is_dir():
        files = [path for path in sorted(root.rglob("*.py")) if not any(part in SKIP for part in path.relative_to(root).parts)][: max(1, args.max_files)]
        base = root
    else:
        parser.error(f"not a Python file or directory: {root}")
    errors = 0
    for path in files:
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors += 1
            print(f"ERROR {path.relative_to(base)}: {exc}")
            continue
        definitions = sum(isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) for node in ast.walk(tree))
        print(f"OK    {path.relative_to(base)}: {len(source.splitlines())} lines, {definitions} definitions")
    if root.is_dir() and len(files) >= max(1, args.max_files):
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    print(f"\nChecked {len(files)} file(s); syntax errors: {errors}.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
