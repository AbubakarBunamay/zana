#!/usr/bin/env python3
"""Assemble bounded Git changes and changed-file contents for review."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SECRET_NAMES = {".env", ".env.local", ".env.production"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
SECRET_PARTS = {"secrets", "credentials", "private_keys"}
REDACTION_PATTERNS = [
    re.compile(r"(?im)(\b(?:[A-Za-z0-9_-]*api[_-]?key|[A-Za-z0-9_-]*access[_-]?token|[A-Za-z0-9_-]*secret|[A-Za-z0-9_-]*password)\b\s*[:=]\s*)([\"']?)[^\s\"',;}]+"),
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b"),
]


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=root, text=True, capture_output=True, timeout=15, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout


def safe_file(path: Path) -> bool:
    return (
        path.name.lower() not in SECRET_NAMES
        and path.suffix.lower() not in SECRET_SUFFIXES
        and not any(part.lower() in SECRET_PARTS for part in path.parts)
    )


def redact(text: str) -> str:
    """Redact common credential assignments and token-shaped strings."""
    text = REDACTION_PATTERNS[0].sub(lambda match: match.group(1) + match.group(2) + "[REDACTED]", text)
    return REDACTION_PATTERNS[1].sub("[REDACTED_TOKEN]", text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--base", help="comparison ref, such as main or HEAD~1")
    parser.add_argument("--staged", action="store_true", help="show staged changes instead of unstaged changes")
    parser.add_argument("--max-chars", type=int, default=40_000)
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    prefix = ["--cached"] if args.staged else []
    diff_args = ["diff", *prefix, "--no-ext-diff", "--unified=3"]
    names_args = ["diff", *prefix, "--name-only"]
    if args.base:
        diff_args.append(args.base)
        names_args.append(args.base)
    try:
        diff = git(root, *diff_args)
        names = [Path(line.strip()) for line in git(root, *names_args).splitlines() if line.strip()]
        untracked = [Path(line.strip()) for line in git(root, "ls-files", "--others", "--exclude-standard").splitlines() if line.strip()]
    except (RuntimeError, FileNotFoundError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))

    sections = [f"# Changed context: {root.name}\nPath: {root}\n"]
    sections.append("\n## Changed paths\n" + ("\n".join(f"- {p}" for p in names + untracked) or "(none)") + "\n")
    if diff:
        sections.append("\n## Diff\n```diff\n" + redact(diff) + "```\n")
    for relative in names + untracked:
        path = (root / relative).resolve()
        if not path.is_file() or not safe_file(path):
            continue
        try:
            contents = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        sections.append(f"\n--- FILE: {relative.as_posix()} ---\n{redact(contents)}\n")

    result = "".join(sections)
    budget = max(0, args.max_chars)
    if len(result) > budget:
        marker = "\n[TRUNCATED TO --max-chars]\n"
        result = result[: max(0, budget - len(marker))] + marker[:budget]
    if args.output:
        output = Path(args.output).expanduser().resolve()
        if output == root or output in {(root / p).resolve() for p in names + untracked}:
            parser.error("refusing to overwrite a changed project file")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result, encoding="utf-8")
        print(f"Wrote {len(result):,} characters to {output}")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
