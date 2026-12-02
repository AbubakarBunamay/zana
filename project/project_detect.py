#!/usr/bin/env python3
"""Detect likely project surfaces and suggest the next agent inspection steps."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target", ".next", "coverage"}

SIGNALS: dict[str, dict[str, tuple[str, ...]]] = {
    "web app": {
        "files": ("package.json", "vite.config.js", "vite.config.ts", "next.config.js", "next.config.ts", "angular.json", "nuxt.config.ts"),
        "extensions": (".jsx", ".tsx", ".vue", ".svelte", ".html", ".css", ".scss"),
        "suggestions": ("audits/webapp_audit.py", "audits/seo_audit.py", "code/api_inventory.py"),
    },
    "mobile app": {
        "files": ("AndroidManifest.xml", "pubspec.yaml", "Podfile", "build.gradle", "build.gradle.kts", "Info.plist"),
        "extensions": (".swift", ".m", ".mm", ".kt", ".dart"),
        "suggestions": ("audits/mobile_app_audit.py", "code/api_inventory.py", "audits/secret_scan.py"),
    },
    "Python/backend": {
        "files": ("pyproject.toml", "requirements.txt", "manage.py", "Dockerfile", "docker-compose.yml"),
        "extensions": (".py",),
        "suggestions": ("code/python_symbols.py", "code/dependency_report.py", "code/python_import_graph.py", "code/api_inventory.py"),
    },
    "API/service": {
        "files": ("openapi.yaml", "openapi.yml", "openapi.json", "swagger.json", "schema.graphql"),
        "extensions": (".graphql", ".proto"),
        "suggestions": ("code/api_inventory.py", "code/dependency_report.py", "audits/secret_scan.py"),
    },
    "data/analytics": {
        "extensions": (".csv", ".tsv", ".jsonl", ".parquet", ".sql", ".ipynb"),
        "directories": ("data", "datasets", "notebooks", "analytics"),
        "suggestions": ("data/csv_profile.py", "data/jsonl_profile.py", "analytics/kpi_report.py", "analytics/funnel_report.py"),
    },
    "marketing/content": {
        "names": ("campaign", "content", "landing", "seo", "utm", "newsletter", "ads", "marketing"),
        "extensions": (".md", ".html", ".csv"),
        "suggestions": ("audits/seo_audit.py", "strategy/campaign_brief.py", "strategy/utm_builder.py", "strategy/decision_matrix.py"),
    },
    "documentation": {
        "extensions": (".md", ".rst", ".adoc"),
        "files": ("README.md", "CHANGELOG.md", "CONTRIBUTING.md"),
        "suggestions": ("agent/markdown_outline.py", "agent/context_audit.py", "audits/check_markdown_links.py"),
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--max-files", type=int, default=5_000)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    evidence: dict[str, list[str]] = defaultdict(list)
    files = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().casefold()):
        if any(part in SKIP for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            files.append(path)
            if len(files) >= max(1, args.max_files):
                break
    for path in files:
        relative = path.relative_to(root).as_posix()
        lower_name = path.name.casefold()
        lower_path = relative.casefold()
        for category, rules in SIGNALS.items():
            if path.name in rules.get("files", ()) or path.suffix.lower() in rules.get("extensions", ()):
                evidence[category].append(relative)
            if any(term in lower_name or term in lower_path for term in rules.get("names", ())):
                evidence[category].append(relative)
            if any(directory in path.relative_to(root).parts for directory in rules.get("directories", ())):
                evidence[category].append(relative)
    results = []
    for category, rules in SIGNALS.items():
        seen = list(dict.fromkeys(evidence.get(category, [])))
        if seen:
            results.append({"category": category, "score": len(seen), "evidence": seen[:8], "suggestions": list(rules.get("suggestions", ()))})
    results.sort(key=lambda item: (-item["score"], item["category"]))
    if args.as_json:
        import json
        print(json.dumps({"project": str(root), "files_scanned": len(files), "matches": results}, indent=2))
    else:
        print(f"Project: {root}\nFiles scanned: {len(files)}\n")
        if not results:
            print("No strong project-type signals detected.")
        for result in results:
            print(f"{result['category']} (score {result['score']})")
            print("  evidence: " + ", ".join(result["evidence"]))
            print("  next: " + ", ".join(result["suggestions"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
