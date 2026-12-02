#!/usr/bin/env python3
"""Build a lightweight Python import graph from ASTs without importing project code."""
from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}


def module_name(path: Path, root: Path) -> str:
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts) or root.name


def collect(root: Path, max_files: int) -> tuple[dict[str, set[str]], set[str], bool]:
    files = [path for path in sorted(root.rglob("*.py")) if not any(part in SKIP for part in path.relative_to(root).parts)]
    truncated = len(files) > max(1, max_files)
    files = files[: max(1, max_files)]
    local_modules = {module_name(path, root) for path in files}
    graph: dict[str, set[str]] = {}
    for path in files:
        name = module_name(path, root)
        imports: set[str] = set()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, UnicodeError, SyntaxError):
            graph[name] = {"<parse-error>"}
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imports.add(node.module)
        graph[name] = imports
    return graph, local_modules, truncated


def mermaid_id(name: str) -> str:
    return "n_" + re.sub(r"\W+", "_", name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=500)
    parser.add_argument("--all", action="store_true", help="include external imports, not only project modules")
    parser.add_argument("--format", choices=("text", "mermaid"), default="text")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    graph, local_modules, truncated = collect(root, args.max_files)
    if args.format == "mermaid":
        print("graph TD")
        emitted: set[tuple[str, str]] = set()
        for source, targets in sorted(graph.items()):
            for target in sorted(targets):
                if not args.all and target not in local_modules and target.split(".", 1)[0] not in {name.split(".", 1)[0] for name in local_modules}:
                    continue
                edge = (source, target)
                if edge not in emitted:
                    print(f'    {mermaid_id(source)}["{source}"] --> {mermaid_id(target)}["{target}"]')
                    emitted.add(edge)
    else:
        for source, targets in sorted(graph.items()):
            visible = sorted(targets if args.all else {target for target in targets if target in local_modules or target.split(".", 1)[0] in {name.split(".", 1)[0] for name in local_modules}})
            if visible:
                print(f"{source} -> {', '.join(visible)}")
    if truncated:
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
