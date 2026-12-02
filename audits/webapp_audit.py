#!/usr/bin/env python3
"""Perform a bounded, local reconnaissance audit of a web application."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".next", "coverage"}
SOURCE_EXTENSIONS = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".html", ".css", ".scss"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    files: list[Path] = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold()):
        if path.is_file() and not any(part in SKIP for part in path.relative_to(root).parts):
            files.append(path)
            if len(files) >= max(1, args.max_files):
                break
    extensions = Counter(path.suffix.lower() or "[no extension]" for path in files)
    frameworks: list[str] = []
    package = root / "package.json"
    package_text = ""
    if package.is_file():
        try:
            package_text = package.read_text(encoding="utf-8")
            package_data = json.loads(package_text)
            if not isinstance(package_data, dict):
                raise ValueError("package.json root is not an object")
            dependencies = {**package_data.get("dependencies", {}), **package_data.get("devDependencies", {})}
            for name, label in (("next", "Next.js"), ("react", "React"), ("vue", "Vue"), ("angular", "Angular"), ("svelte", "Svelte"), ("nuxt", "Nuxt"), ("remix", "Remix")):
                if name in dependencies:
                    frameworks.append(label)
        except (OSError, UnicodeError, json.JSONDecodeError):
            frameworks.append("package.json present but invalid/unreadable")
    routes = [path.relative_to(root).as_posix() for path in files if any(part in {"pages", "app", "routes", "views"} for part in path.relative_to(root).parts) and path.suffix.lower() in SOURCE_EXTENSIONS]
    env_refs = 0
    forms = 0
    images = 0
    missing_alt = 0
    for path in files:
        if path.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        env_refs += len(re.findall(r"(?:process\.env|import\.meta\.env|env\[)", text))
        forms += len(re.findall(r"<form\b|\buseForm\b|\bonSubmit\b", text, re.IGNORECASE))
        for match in re.finditer(r"<img\b([^>]*)>", text, re.IGNORECASE):
            images += 1
            if not re.search(r"\balt\s*=", match.group(1), re.IGNORECASE):
                missing_alt += 1
    result = {
        "project": str(root),
        "files_scanned": len(files),
        "frameworks": frameworks,
        "extensions": dict(extensions.most_common()),
        "route_like_files": routes[:100],
        "environment_references": env_refs,
        "form_like_references": forms,
        "images": images,
        "images_without_alt": missing_alt,
        "next_checks": ["code/api_inventory.py", "audits/seo_audit.py", "audits/secret_scan.py", "code/test_inventory.py"],
    }
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Web app: {root}\nFiles scanned: {len(files)}\nFrameworks: {', '.join(frameworks) or '(not detected)'}")
        print(f"Route-like files: {len(routes)}\nEnvironment references: {env_refs}\nForm-like references: {forms}\nImages: {images}; missing alt: {missing_alt}")
        print("\nExtensions: " + ", ".join(f"{key}={value}" for key, value in extensions.most_common()))
        if routes:
            print("\nRoute-like files:\n  " + "\n  ".join(routes[:30]))
        print("\nSuggested next checks: " + ", ".join(result["next_checks"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
