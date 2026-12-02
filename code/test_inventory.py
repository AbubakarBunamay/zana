#!/usr/bin/env python3
"""Inventory tests and test-like functions without executing them."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def test_files(root: Path, max_files: int) -> list[Path]:
    candidates: list[Path] = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold()):
        if not path.is_file() or any(part in SKIP for part in path.relative_to(root).parts):
            continue
        lower = path.as_posix().casefold()
        if path.name.startswith("test_") or path.name.endswith("_test.py") or "/tests/" in f"/{lower}/" or "/test/" in f"/{lower}/":
            candidates.append(path)
        if len(candidates) >= max(1, max_files):
            break
    return candidates


def python_tests(path: Path) -> tuple[list[tuple[int, str]], str | None]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as exc:
        return [], str(exc)
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            found.append((node.lineno, node.name))
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            found.append((node.lineno, node.name))
    return sorted(found), None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=1_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    files = test_files(root, args.max_files)
    total = 0
    parse_errors = 0
    for path in files:
        found, error = python_tests(path) if path.suffix == ".py" else ([], None)
        if error:
            parse_errors += 1
            print(f"ERROR {path.relative_to(root)}: {error}")
            continue
        total += len(found)
        detail = ", ".join(f"{name}@{line}" for line, name in found) or "no Python test symbols detected"
        print(f"{path.relative_to(root)}: {detail}")
    print(f"\nTest-like files: {len(files)}; Python test symbols: {total}; parse errors: {parse_errors}.")
    return 1 if parse_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
