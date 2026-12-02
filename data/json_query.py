#!/usr/bin/env python3
"""Read a JSON value using a small dot-and-index path expression."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

TOKEN = re.compile(r"([^\.\[\]]+)|\[(\d+)\]")


def select(value: Any, expression: str) -> Any:
    if not expression or expression == ".":
        return value
    current = value
    for match in TOKEN.finditer(expression):
        if match.group(1):
            if not isinstance(current, dict) or match.group(1) not in current:
                raise KeyError(match.group(1))
            current = current[match.group(1)]
        else:
            index = int(match.group(2))
            if not isinstance(current, list):
                raise TypeError(f"expected an array before [{index}]")
            current = current[index]
    return current


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("path", nargs="?", default=".", help="dot path such as users[0].email; default prints the whole document")
    parser.add_argument("--compact", action="store_true")
    parser.add_argument("--max-chars", type=int, default=50_000)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    try:
        value = json.loads(source.read_text(encoding="utf-8"))
        selected = select(value, args.path)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        parser.error(str(exc))
    text = json.dumps(selected, ensure_ascii=False, separators=(",", ":") if args.compact else None, indent=None if args.compact else 2) + "\n"
    if len(text) > max(0, args.max_chars):
        marker = "[TRUNCATED TO --max-chars]\n"
        text = text[: max(0, args.max_chars - len(marker))] + marker[: max(0, args.max_chars)]
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
