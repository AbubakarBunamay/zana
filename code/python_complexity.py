#!/usr/bin/env python3
"""Report simple AST-based Python function complexity signals."""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}
MATCH_CASE = getattr(ast, "match_case", type(None))


@dataclass
class Metric:
    path: Path
    name: str
    line: int
    lines: int
    complexity: int
    statements: int
    max_depth: int


class FunctionMetric(ast.NodeVisitor):
    def __init__(self) -> None:
        self.complexity = 1
        self.statements = 0
        self.max_depth = 0
        self.depth = 0

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, ast.stmt):
            self.statements += 1
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.comprehension, MATCH_CASE)):
            self.complexity += 1
            self.depth += 1
            self.max_depth = max(self.max_depth, self.depth)
            super().generic_visit(node)
            self.depth -= 1
            return
        if isinstance(node, ast.BoolOp):
            self.complexity += max(0, len(node.values) - 1)
        super().generic_visit(node)


class Collector(ast.NodeVisitor):
    def __init__(self, path: Path) -> None:
        self.path = path
        self.metrics: list[Metric] = []
        self.scope: list[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node)

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        visitor = FunctionMetric()
        for child in node.body:
            visitor.visit(child)
        end_line = node.end_lineno or node.lineno
        self.metrics.append(Metric(self.path, ".".join([*self.scope, node.name]), node.lineno, end_line - node.lineno + 1, visitor.complexity, visitor.statements, visitor.max_depth))
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--min-complexity", type=int, default=1)
    parser.add_argument("--max-files", type=int, default=5_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    files = [root] if root.is_file() else [path for path in sorted(root.rglob("*.py")) if not any(part in SKIP for part in path.relative_to(root).parts)][: max(1, args.max_files)]
    base = root.parent if root.is_file() else root
    all_metrics: list[Metric] = []
    errors = 0
    for path in files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors += 1
            print(f"ERROR {path.relative_to(base)}: {exc}")
            continue
        collector = Collector(path)
        collector.visit(tree)
        all_metrics.extend(collector.metrics)
    for metric in sorted((item for item in all_metrics if item.complexity >= args.min_complexity), key=lambda item: (-item.complexity, -item.statements, str(item.path))):
        print(f"{metric.complexity:>3}  {metric.statements:>4} stmts  {metric.lines:>4} lines  depth={metric.max_depth:<2} {metric.path.relative_to(base)}:{metric.line} {metric.name}")
    print(f"\nFunctions: {len(all_metrics)}; reported: {sum(item.complexity >= args.min_complexity for item in all_metrics)}; parse errors: {errors}.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
