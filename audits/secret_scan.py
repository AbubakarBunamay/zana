#!/usr/bin/env python3
"""Find likely secrets by filename and pattern without printing secret values."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".cache"}
TEXT_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env", ".md", ".txt", ".sh", ".sql"}
CONTENT_PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("openai-style-key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("credential-assignment", re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|secret)\b\s*[:=]\s*['\"]?[^\s'\";,}]+")),
]
SENSITIVE_NAMES = {".env", ".env.local", ".env.production", "credentials.json", "service-account.json"}
SENSITIVE_PARTS = {"secrets", "credentials", "private_keys"}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}


def scan(root: Path, max_files: int) -> tuple[list[tuple[Path, int | None, str]], bool]:
    findings: list[tuple[Path, int | None, str]] = []
    scanned = 0
    truncated = False
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold()):
        if any(part in SKIP for part in path.relative_to(root).parts) or not path.is_file():
            continue
        scanned += 1
        if path.name.lower() in SENSITIVE_NAMES or path.suffix.lower() in SENSITIVE_SUFFIXES or any(part.lower() in SENSITIVE_PARTS for part in path.parts):
            findings.append((path, None, "sensitive-looking filename/path"))
        if path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {"Dockerfile", "Makefile"}:
            if scanned >= max(1, max_files):
                truncated = True
                break
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, 1):
            for label, pattern in CONTENT_PATTERNS:
                if pattern.search(line):
                    findings.append((path, number, label))
                    break
        if scanned >= max(1, max_files):
            truncated = True
            break
    return findings, truncated


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    findings, truncated = scan(root, args.max_files)
    for path, line, label in findings:
        location = f"{path}:{line}" if line is not None else str(path)
        print(f"{location}: {label}")
    if truncated:
        print(f"Scan stopped at --max-files={args.max_files}; results may be incomplete.")
    print(f"\nFindings: {len(findings)}. Secret values were not printed.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
