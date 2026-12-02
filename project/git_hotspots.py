#!/usr/bin/env python3
"""Rank files by recent Git touch frequency to guide agent attention."""
from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from pathlib import Path


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, text=True, capture_output=True, timeout=20, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--since", default="180 days ago", help="Git date expression, e.g. '90 days ago' or '2026-01-01'")
    parser.add_argument("--max-results", type=int, default=30)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    try:
        raw = git(root, "log", f"--since={args.since}", "--name-only", "--format=%H")
    except (RuntimeError, FileNotFoundError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    counts: Counter[str] = Counter()
    commits = 0
    for line in raw.splitlines():
        if len(line) == 40 and all(char in "0123456789abcdef" for char in line.lower()):
            commits += 1
        elif line.strip():
            counts[line.strip()] += 1
    print(f"Project: {root}\nCommits since {args.since}: {commits}\n")
    for path, count in counts.most_common(max(1, args.max_results)):
        print(f"{count:>4}  {path}")
    if len(counts) > args.max_results:
        print(f"... {len(counts) - args.max_results} additional file(s) omitted")
    print(f"\nFiles touched: {len(counts)}. Hotspot frequency is a navigation signal, not proof of defect risk.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
