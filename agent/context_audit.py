#!/usr/bin/env python3
"""Audit agent guidance files for size, age, and broken local Markdown links."""
from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

GUIDANCE_NAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "COPILOT.md", "README.md", "CONTRIBUTING.md"}
LINK = re.compile(r"!?\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))")


def guidance_files(root: Path) -> list[Path]:
    return sorted(
        (path for path in root.rglob("*.md") if path.name in GUIDANCE_NAMES or ".agents" in path.parts or ".codex" in path.parts),
        key=lambda path: path.as_posix().casefold(),
    )


def inspect(path: Path, root: Path, stale_days: int) -> dict[str, object]:
    try:
        text = path.read_text(encoding="utf-8")
        stat = path.stat()
    except (OSError, UnicodeError) as exc:
        return {"path": path.relative_to(root).as_posix(), "error": str(exc)}
    age_days = (datetime.now(timezone.utc) - datetime.fromtimestamp(stat.st_mtime, timezone.utc)).days
    missing: list[str] = []
    for match in LINK.finditer(text):
        target = unquote(match.group(1) or match.group(2) or "").strip()
        parts = urlsplit(target)
        if not target or parts.scheme or parts.netloc or target.startswith("#") or not parts.path:
            continue
        destination = (path.parent / parts.path).resolve()
        if not destination.exists():
            missing.append(parts.path)
    return {
        "path": path.relative_to(root).as_posix(),
        "bytes": stat.st_size,
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "tokens": round(len(text) / 4),
        "age_days": age_days,
        "stale": age_days > stale_days,
        "missing": missing,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--stale-days", type=int, default=180)
    parser.add_argument("--max-files", type=int, default=100)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    files = guidance_files(root)[: max(1, args.max_files)]
    if not files:
        print("No common agent guidance files found.")
        return 0
    problems = 0
    for path in files:
        result = inspect(path, root, args.stale_days)
        if "error" in result:
            problems += 1
            print(f"ERROR {result['path']}: {result['error']}")
            continue
        flags: list[str] = []
        if result["stale"]:
            flags.append(f"stale>{args.stale_days}d")
            problems += 1
        if result["missing"]:
            flags.append(f"missing-links={len(result['missing'])}")
            problems += len(result["missing"])
        suffix = " | " + ", ".join(flags) if flags else ""
        print(f"{result['path']}: {result['bytes']:,} bytes, {result['lines']:,} lines, ~{result['tokens']:,} tokens, age={result['age_days']}d{suffix}")
        for missing in result["missing"]:
            print(f"  missing: {missing}")
    print(f"\nAudited {len(files)} guidance file(s); flagged issues: {problems}.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
