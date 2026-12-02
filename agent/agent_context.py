#!/usr/bin/env python3
"""Build a small, secret-aware project context bundle for an agent."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".next", "dist", "build", "target"}
GUIDES = {
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md", "CONTRIBUTING.md",
    "pyproject.toml", "package.json", "Cargo.toml", "go.mod", "Makefile",
}
SECRET_PARTS = {".env", "secrets", "credentials", "private_keys"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
TOKEN_PATTERNS = [
    re.compile(r"(?im)(\b(?:[A-Za-z0-9_-]*api[_-]?key|[A-Za-z0-9_-]*access[_-]?token|[A-Za-z0-9_-]*secret|[A-Za-z0-9_-]*password)\b\s*[:=]\s*)([\"']?)[^\s\"',;}]+"),
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b"),
]


def safe_file(path: Path) -> bool:
    """Return whether a path is suitable for inclusion in an agent bundle."""
    name = path.name.lower()
    return not (
        name in {".env", ".env.local", ".env.production"}
        or path.suffix.lower() in SECRET_SUFFIXES
        or any(part.lower() in SECRET_PARTS for part in path.parts)
    )


def redact(text: str) -> str:
    """Redact common credential assignments and token-shaped strings."""
    text = TOKEN_PATTERNS[0].sub(lambda match: match.group(1) + match.group(2) + "[REDACTED]", text)
    return TOKEN_PATTERNS[1].sub("[REDACTED_TOKEN]", text)


def git_output(root: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", *args], cwd=root, text=True, capture_output=True, timeout=8, check=False
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def project_files(root: Path, limit: int) -> tuple[list[Path], bool]:
    found: list[Path] = []
    truncated = False
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold()):
        if any(part in SKIP for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            found.append(path)
            if len(found) >= max(1, limit):
                truncated = True
                break
    return found, truncated


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-chars", type=int, default=30_000, help="maximum output size")
    parser.add_argument("--max-files", type=int, default=120, help="maximum inventory entries")
    parser.add_argument("-o", "--output", help="write the bundle to this separate path")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    sections: list[str] = [f"# Agent context: {root.name}\nPath: {root}\n"]
    branch = git_output(root, "branch", "--show-current")
    status = git_output(root, "status", "--short")
    if branch or (root / ".git").exists():
        sections.append(f"\n## Git\nBranch: {branch or '(unknown)'}\nStatus:\n{status or 'clean'}\n")

    files, truncated = project_files(root, args.max_files)
    inventory = "\n".join(f"- {path.relative_to(root).as_posix()}" for path in files)
    suffix = "\n- ... inventory truncated" if truncated else ""
    sections.append(f"\n## File inventory\n{inventory}{suffix}\n")

    selected: list[Path] = []
    for name in GUIDES:
        candidate = root / name
        if candidate.is_file() and safe_file(candidate):
            selected.append(candidate)
    for path in files:
        if path in selected or path.parent != root:
            continue
        if path.name in {"requirements.txt", "requirements-dev.txt", "uv.lock", "poetry.lock"} and safe_file(path):
            selected.append(path)

    for path in selected:
        try:
            contents = redact(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError):
            continue
        sections.append(f"\n--- FILE: {path.relative_to(root).as_posix()} ---\n{contents}\n")

    result = "".join(sections)
    budget = max(0, args.max_chars)
    if len(result) > budget:
        marker = "\n[TRUNCATED TO --max-chars]\n"
        result = result[: max(0, budget - len(marker))] + marker[:budget]

    if args.output:
        output = Path(args.output).expanduser().resolve()
        if output == root or output in {path.resolve() for path in selected}:
            parser.error("refusing to overwrite a project input file")
        try:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(result, encoding="utf-8")
        except OSError as exc:
            parser.error(str(exc))
        print(f"Wrote {len(result):,} characters to {output}")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
