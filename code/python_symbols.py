#!/usr/bin/env python3
"""List Python modules, imports, classes, and functions without importing code."""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def python_files(root: Path, max_files: int) -> tuple[list[Path], bool]:
    files: list[Path] = []
    for path in sorted(root.rglob("*.py"), key=lambda item: item.as_posix().casefold()):
        if any(part in SKIP for part in path.relative_to(root).parts):
            continue
        files.append(path)
        if len(files) >= max(1, max_files):
            return files, True
    return files, False


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return "?"


class SymbolVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.symbols: list[dict[str, object]] = []
        self.scope: list[str] = []
        self.imports: list[str] = []

    def visit_Import(self, node: ast.Import) -> None:
        self.imports.extend(alias.name for alias in node.names)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        prefix = "." * node.level + (node.module or "")
        self.imports.append(prefix or ".")
        self.generic_visit(node)

    def _definition(self, node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef, kind: str) -> None:
        qualified = ".".join([*self.scope, node.name])
        self.symbols.append({"kind": kind, "name": qualified, "line": node.lineno, "end_line": node.end_lineno})
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._definition(node, "class")

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._definition(node, "function")

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._definition(node, "async function")


def inspect(path: Path, root: Path) -> dict[str, object]:
    relative = path.relative_to(root).as_posix()
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
    except (OSError, UnicodeError, SyntaxError) as exc:
        return {"path": relative, "error": str(exc)}
    visitor = SymbolVisitor()
    visitor.visit(tree)
    return {"path": relative, "lines": len(path.read_text(encoding="utf-8").splitlines()), "imports": sorted(set(visitor.imports)), "symbols": visitor.symbols}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=500)
    parser.add_argument("--imports", action="store_true", help="include imports in text output")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if root.is_file() and root.suffix == ".py":
        files, truncated = [root], False
        root = root.parent
    elif root.is_dir():
        files, truncated = python_files(root, args.max_files)
    else:
        parser.error(f"not a Python file or directory: {root}")
    records = [inspect(path, root) for path in files]
    if args.as_json:
        print(json.dumps({"files": records, "truncated": truncated}, indent=2))
        return 1 if any("error" in record for record in records) else 0
    errors = 0
    for record in records:
        path = record["path"]
        if "error" in record:
            errors += 1
            print(f"{path}: ERROR: {record['error']}")
            continue
        print(f"{path} ({record['lines']} lines)")
        if args.imports and record["imports"]:
            print("  imports: " + ", ".join(record["imports"]))
        for symbol in record["symbols"]:
            print(f"  {symbol['kind']} {symbol['name']} (line {symbol['line']})")
    if truncated:
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
