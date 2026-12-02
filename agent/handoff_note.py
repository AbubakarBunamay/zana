#!/usr/bin/env python3
"""Create a concise Markdown handoff note for the next agent or human."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def section(title: str, values: list[str]) -> str:
    if not values:
        return f"## {title}\n\n- None recorded\n"
    return f"## {title}\n\n" + "\n".join(f"- {value}" for value in values) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--status", default="in progress")
    parser.add_argument("--done", action="append", default=[])
    parser.add_argument("--remaining", action="append", default=[])
    parser.add_argument("--decision", action="append", default=[])
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--risk", action="append", default=[])
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    text = "\n".join(
        [
            f"# Handoff: {args.task}",
            "",
            f"Status: **{args.status}**",
            "",
            section("Completed", args.done),
            section("Remaining", args.remaining),
            section("Decisions", args.decision),
            section("Relevant files", args.file),
            section("Risks and unknowns", args.risk),
            "## Next action\n\n- Confirm the remaining items and run the narrowest relevant verification.\n",
        ]
    )
    if args.output:
        output = Path(args.output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        print(f"Wrote handoff to {output}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
