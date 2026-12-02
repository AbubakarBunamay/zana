#!/usr/bin/env python3
"""Inventory likely HTTP, RPC, and GraphQL endpoints without executing application code."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".next", "coverage"}
TEXT_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".java", ".kt", ".go", ".rb", ".php", ".rs", ".cs", ".yaml", ".yml", ".json", ".graphql", ".gql"}
PATTERNS = [
    ("decorator", re.compile(r"@(?:app|api|router|bp|blueprint)\.(get|post|put|patch|delete|options|head)\(\s*['\"]([^'\"]+)")),
    ("express", re.compile(r"\b(?:app|router)\.(get|post|put|patch|delete|use)\(\s*['\"]([^'\"]+)")),
    ("django", re.compile(r"\bpath\(\s*['\"]([^'\"]+)['\"]")),
    ("rails", re.compile(r"\b(get|post|put|patch|delete)\s+['\"]([^'\"]+)")),
    ("graphql", re.compile(r"^\s*(type|query|mutation|subscription)\s+([A-Za-z_][A-Za-z0-9_]*)")),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    parser.add_argument("--max-results", type=int, default=300)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")
    paths = [root] if root.is_file() else sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold())
    findings: list[tuple[str, int, str, str]] = []
    scanned = 0
    base = root.parent if root.is_file() else root
    for path in paths:
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        if not root.is_file() and any(part in SKIP for part in path.relative_to(root).parts):
            continue
        scanned += 1
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, 1):
            for kind, pattern in PATTERNS:
                if kind == "graphql" and path.suffix.lower() not in {".graphql", ".gql"}:
                    continue
                match = pattern.search(line)
                if match:
                    if kind == "django":
                        method, route = "route", match.group(1)
                    else:
                        method, route = match.group(1).upper(), match.group(2)
                    findings.append((path.relative_to(base).as_posix(), number, method, route))
                    break
        if scanned >= max(1, args.max_files):
            break
    for path, line, method, route in findings[: max(1, args.max_results)]:
        print(f"{method:<10} {route:<45} {path}:{line}")
    if len(findings) > args.max_results:
        print(f"... {len(findings) - args.max_results} additional endpoint(s) omitted")
    if scanned >= args.max_files:
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    print(f"\nScanned {scanned} text file(s); endpoint-like findings: {len(findings)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
