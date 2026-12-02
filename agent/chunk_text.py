#!/usr/bin/env python3
"""Print bounded, line-aware chunks of a text file for token-efficient inspection."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SECRET_NAMES = {".env", ".env.local", ".env.production", "credentials.json", "service-account.json"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
SECRET_PARTS = {"secrets", "credentials", "private_keys"}


def safe(path: Path) -> bool:
    return not (path.name.lower() in SECRET_NAMES or path.suffix.lower() in SECRET_SUFFIXES or any(part.lower() in SECRET_PARTS for part in path.parts))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-chars", type=int, default=8_000)
    parser.add_argument("--overlap-lines", type=int, default=0)
    parser.add_argument("--max-chunks", type=int, default=50)
    parser.add_argument("--allow-sensitive", action="store_true", help="allow explicitly selected secret-looking paths")
    args = parser.parse_args()
    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        parser.error(f"not a file: {path}")
    if not args.allow_sensitive and not safe(path):
        parser.error("refusing to chunk a secret-looking path; use --allow-sensitive only after reviewing the file")
    if args.max_chars < 1:
        parser.error("--max-chars must be positive")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    chunks: list[tuple[int, int, str]] = []
    start = 0
    while start < len(lines) and len(chunks) < max(1, args.max_chunks):
        current: list[str] = []
        size = 0
        end = start
        while end < len(lines):
            addition = lines[end] + ("\n" if end < len(lines) - 1 else "")
            if current and size + len(addition) > args.max_chars:
                break
            if not current and len(addition) > args.max_chars:
                current.append(addition[: args.max_chars] + "\n[LONG LINE FRAGMENT]\n")
                end += 1
                break
            current.append(addition)
            size += len(addition)
            end += 1
        chunks.append((start + 1, end, "".join(current)))
        next_start = end - max(0, args.overlap_lines)
        start = max(end, next_start) if end >= len(lines) else max(start + 1, next_start)
    for number, (first, last, text) in enumerate(chunks, 1):
        print(f"--- CHUNK {number}/{len(chunks)}: {path} lines {first}-{last} ---")
        sys.stdout.write(text)
        if not text.endswith("\n"):
            print()
    if start < len(lines):
        print(f"[TRUNCATED: stopped at --max-chunks={args.max_chunks}]", file=sys.stderr)
    print(f"\nChunks: {len(chunks)}; source lines: {len(lines):,}; approximate characters emitted: {sum(len(text) for _, _, text in chunks):,}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
