#!/usr/bin/env python3
"""Find likely unused Python imports with a conservative AST heuristic."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def findings(path: Path) -> list[tuple[int, str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError):
        return []
    imported: list[tuple[str, int, str]] = []
    used: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.append((alias.asname or alias.name.split(".", 1)[0], node.lineno, f"import {alias.name}"))
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            for alias in node.names:
                if alias.name != "*":
                    imported.append((alias.asname or alias.name, node.lineno, f"from {node.module or '.'} import {alias.name}"))
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            used.add(node.id)
    return [(line, text) for name, line, text in imported if name not in used and not name.startswith("_")]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if root.is_file() and root.suffix == ".py":
        files, base = [root], root.parent
    elif root.is_dir():
        files, base = [path for path in sorted(root.rglob("*.py")) if not any(part in SKIP for part in path.relative_to(root).parts)][: max(1, args.max_files)], root
    else:
        parser.error(f"not a Python file or directory: {root}")
    total = 0
    for path in files:
        for line, text in findings(path):
            print(f"{path.relative_to(base)}:{line}: {text}")
            total += 1
    if not total:
        print("No likely unused imports found.")
    print(f"\nFindings: {total}. Heuristic only; dynamic imports, __all__, decorators, and framework conventions can produce false positives.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
