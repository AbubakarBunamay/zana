#!/usr/bin/env python3
"""Rank text files against an intent query for token-efficient agent navigation."""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".cache"}
TEXT_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".html", ".css", ".scss", ".json", ".yaml", ".yml", ".toml", ".md", ".txt", ".sh", ".sql", ".go", ".rs", ".java", ".kt", ".swift", ".c", ".h", ".cpp", ".cs", ".rb", ".php", ".xml", ".ini", ".cfg"}
SECRET_NAMES = {".env", ".env.local", ".env.production", "credentials.json", "service-account.json"}
SECRET_PARTS = {"secrets", "credentials", "private_keys"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}


@dataclass(frozen=True)
class Match:
    score: int
    path: Path
    occurrences: int
    lines: tuple[int, ...]


def safe(path: Path) -> bool:
    return not (
        path.name.lower() in SECRET_NAMES
        or path.suffix.lower() in SECRET_SUFFIXES
        or any(part.lower() in SECRET_PARTS for part in path.parts)
    )


def rank(path: Path, root: Path, terms: list[str], phrase: str, max_bytes: int) -> Match | None:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if len(text.encode("utf-8", errors="ignore")) > max_bytes:
        return None
    lowered = text.casefold()
    relative = path.relative_to(root).as_posix().casefold()
    name = path.name.casefold()
    occurrences = sum(lowered.count(term) for term in terms)
    path_hits = sum(relative.count(term) for term in terms)
    score = occurrences + path_hits * 5
    if phrase and phrase in lowered:
        score += 15
    for term in terms:
        if term in name:
            score += 10
    if score == 0:
        return None
    lines = tuple(number for number, line in enumerate(text.splitlines(), 1) if any(term in line.casefold() for term in terms))
    return Match(score, path, occurrences, lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="words or phrase describing the code you need")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-results", type=int, default=20)
    parser.add_argument("--max-files", type=int, default=5_000)
    parser.add_argument("--max-bytes", type=int, default=750_000, help="skip individual files larger than this")
    parser.add_argument("--show-lines", action="store_true", help="show matching line numbers")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")
    terms = [term.casefold() for term in re.findall(r"[\w.-]+", args.query) if len(term) > 1]
    if not terms:
        parser.error("query must contain at least one searchable word")
    phrase = " ".join(terms)
    paths = [root] if root.is_file() else sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold())
    matches: list[Match] = []
    scanned = 0
    for path in paths:
        if not path.is_file() or not safe(path) or (path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {"Dockerfile", "Makefile"}):
            continue
        if not root.is_file() and any(part in SKIP for part in path.relative_to(root).parts):
            continue
        scanned += 1
        result = rank(path, root.parent if root.is_file() else root, terms, phrase, max(1, args.max_bytes))
        if result:
            matches.append(result)
        if scanned >= max(1, args.max_files):
            break
    base = root.parent if root.is_file() else root
    for match in sorted(matches, key=lambda item: (-item.score, item.path.as_posix()))[: max(1, args.max_results)]:
        line_info = f" lines={','.join(map(str, match.lines[:20]))}" if args.show_lines else ""
        print(f"{match.score:>4}  {match.path.relative_to(base)}  occurrences={match.occurrences}{line_info}")
    omitted = max(0, len(matches) - max(1, args.max_results))
    if omitted:
        print(f"... {omitted} additional match(es) omitted")
    if scanned >= max(1, args.max_files):
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    print(f"\nRanked {scanned} text file(s); matches: {len(matches)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
