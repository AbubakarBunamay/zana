#!/usr/bin/env python3
"""Audit local HTML and Markdown for basic SEO/content completeness signals."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".next"}


def inspect(path: Path) -> dict[str, object]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"error": str(exc)}
    html = path.suffix.lower() in {".html", ".htm"}
    title = bool(re.search(r"<title\b[^>]*>\s*.+?\s*</title>", text, re.IGNORECASE | re.DOTALL)) if html else bool(re.search(r"^#\s+\S+", text, re.MULTILINE))
    description = bool(re.search(r"<meta\b[^>]*name\s*=\s*['\"]description['\"]", text, re.IGNORECASE)) if html else True
    h1 = len(re.findall(r"<h1\b|^#\s+", text, re.IGNORECASE | re.MULTILINE))
    links = len(re.findall(r"href\s*=|\[[^]]+\]\([^)]*\)", text, re.IGNORECASE))
    images = len(re.findall(r"<img\b|!\[[^]]*\]\(", text, re.IGNORECASE))
    missing_alt = len(re.findall(r"<img\b(?![^>]*\balt\s*=)[^>]*>", text, re.IGNORECASE | re.DOTALL)) if html else 0
    canonical = bool(re.search(r"rel\s*=\s*['\"]canonical['\"]", text, re.IGNORECASE)) if html else False
    open_graph = len(re.findall(r"property\s*=\s*['\"]og:", text, re.IGNORECASE)) if html else 0
    return {"title": title, "description": description, "h1": h1, "links": links, "images": images, "missing_alt": missing_alt, "canonical": canonical, "open_graph": open_graph}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=500)
    parser.add_argument("--all", action="store_true", help="include files without obvious content signals")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error(f"path does not exist: {root}")
    paths = [root] if root.is_file() else [path for path in sorted(root.rglob("*")) if path.suffix.lower() in {".html", ".htm", ".md"} and not any(part in SKIP for part in path.relative_to(root).parts)][: max(1, args.max_files)]
    base = root.parent if root.is_file() else root
    issues = 0
    for path in paths:
        result = inspect(path)
        if "error" in result:
            issues += 1
            print(f"ERROR {path.relative_to(base)}: {result['error']}")
            continue
        flags = []
        if not result["title"]: flags.append("missing-title")
        if not result["description"]: flags.append("missing-description")
        if result["h1"] != 1: flags.append(f"h1-count={result['h1']}")
        if result["missing_alt"]: flags.append(f"missing-alt={result['missing_alt']}")
        if path.suffix.lower() in {".html", ".htm"} and not result["canonical"]: flags.append("missing-canonical")
        if flags: issues += len(flags)
        if flags or args.all:
            print(f"{path.relative_to(base)}: " + ", ".join(flags or ["no basic issues"]) + f" | links={result['links']} images={result['images']} og={result['open_graph']}")
    print(f"\nAudited {len(paths)} content file(s); issue flags: {issues}.")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
