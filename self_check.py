#!/usr/bin/env python3
"""Run lightweight health checks across Zana."""
from __future__ import annotations

import argparse
import ast
import subprocess
import sys
from pathlib import Path


def check_syntax(path: Path) -> str | None:
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as exc:
        return str(exc)
    return None


def check_help(path: Path) -> str | None:
    try:
        result = subprocess.run(
            [sys.executable, str(path), "--help"],
            cwd=path.parent,
            text=True,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return str(exc)
    if result.returncode:
        return (result.stderr or result.stdout).strip()[:300] or f"exit code {result.returncode}"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".", help="repository directory (default: current directory)")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    scripts = sorted(
        (
            path
            for path in root.rglob("*.py")
            if not any(part in {".git", "__pycache__"} for part in path.relative_to(root).parts)
        ),
        key=lambda path: path.relative_to(root).as_posix().casefold(),
    )
    failures = 0
    for script in scripts:
        syntax_error = check_syntax(script)
        if syntax_error:
            failures += 1
            print(f"FAIL syntax {script.relative_to(root)}: {syntax_error}")
            continue
        help_error = check_help(script)
        if help_error:
            failures += 1
            print(f"FAIL help   {script.relative_to(root)}: {help_error}")
        else:
            print(f"OK          {script.relative_to(root)}")
    print(f"\nChecked {len(scripts)} script(s); failures: {failures}.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
