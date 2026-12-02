#!/usr/bin/env python3
"""Perform bounded local reconnaissance of Android, iOS, Flutter, and React Native projects."""
from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", ".gradle", "Pods"}
EXTENSIONS = {".kt", ".java", ".swift", ".m", ".mm", ".dart", ".tsx", ".jsx", ".xml", ".plist", ".gradle", ".kts"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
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
    names = {path.name for path in files}
    platforms: list[str] = []
    if "AndroidManifest.xml" in names or any(path.suffix in {".kt", ".java", ".gradle", ".kts"} for path in files):
        platforms.append("Android")
    if "Info.plist" in names or "Podfile" in names or any(path.suffix in {".swift", ".m", ".mm"} for path in files):
        platforms.append("iOS")
    if "pubspec.yaml" in names or any(path.suffix == ".dart" for path in files):
        platforms.append("Flutter")
    if "package.json" in names and any(path.suffix in {".tsx", ".jsx"} for path in files):
        platforms.append("React Native candidate")
    permissions: Counter[str] = Counter()
    deep_links = 0
    env_refs = 0
    for path in files:
        if path.suffix.lower() not in EXTENSIONS and path.name not in {"AndroidManifest.xml", "Info.plist"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for permission in re.findall(r"android\.permission\.([A-Z_]+)", text):
            permissions[permission] += 1
        deep_links += len(re.findall(r"(?:deep.?link|intent-filter|universal.?link|applinks:)", text, re.IGNORECASE))
        env_refs += len(re.findall(r"(?:BuildConfig\.|process\.env|dotenv|environment\.)", text, re.IGNORECASE))
    extensions = Counter(path.suffix.lower() or "[no extension]" for path in files)
    print(f"Mobile project: {root}\nFiles scanned: {len(files)}\nPlatforms: {', '.join(dict.fromkeys(platforms)) or '(not detected)'}")
    print(f"Deep-link-like references: {deep_links}\nEnvironment/config references: {env_refs}")
    print("Permissions:")
    print("  " + (", ".join(f"{name}={count}" for name, count in permissions.items()) or "(none detected)"))
    print("\nExtensions: " + ", ".join(f"{key}={value}" for key, value in extensions.most_common()))
    print("\nSuggested next checks: code/api_inventory.py, audits/secret_scan.py, code/dependency_report.py, code/test_inventory.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
