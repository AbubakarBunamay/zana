#!/usr/bin/env python3
"""Find the best Zana helper for a plain-language need."""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

ALIASES = {
    "context": "agent prompt tokens repository handoff",
    "prompt": "agent context tokens bundle",
    "review": "diff changes complexity tests secrets handoff",
    "web": "frontend routes html seo",
    "mobile": "android ios flutter permissions deep links",
    "marketing": "campaign audience positioning utm seo conversion",
    "research": "sources claims evidence confidence decision",
    "analytics": "kpi funnel cohort experiment csv metrics",
    "data": "csv json jsonl profile query metrics",
    "security": "secret credentials archive permissions risk",
    "handoff": "status decisions remaining files risks",
}
TAGS = {
    "agent_context.py": "agent context repository handoff tokens",
    "changed_context.py": "review diff changes handoff redaction",
    "context_pack.py": "context prompt tokens selected files redaction",
    "file_rank.py": "search intent relevant files navigation",
    "chunk_text.py": "split large document tokens context budget",
    "project_detect.py": "project type web mobile backend data marketing",
    "role_playbook.py": "agent role engineer product marketing analyst qa launch",
    "handoff_note.py": "handoff status decisions remaining risks",
    "webapp_audit.py": "web frontend routes forms accessibility",
    "mobile_app_audit.py": "mobile android ios flutter react native permissions",
    "api_inventory.py": "api routes endpoints graphql http",
    "seo_audit.py": "seo html markdown title description links images",
    "campaign_brief.py": "marketing campaign audience positioning offer",
    "utm_builder.py": "marketing attribution tracking campaign URL",
    "source_register.py": "research evidence sources claims confidence",
    "decision_matrix.py": "decision options weighted scoring",
    "kpi_report.py": "analytics metrics time series rolling average",
    "funnel_report.py": "analytics conversion funnel users",
    "experiment_report.py": "analytics ab test experiment lift",
    "cohort_retention.py": "analytics cohorts retention users",
    "risk_register.py": "risk probability impact owner",
    "secret_scan.py": "security secrets credentials tokens",
    "archive_inventory.py": "archive zip tar traversal security",
    "test_inventory.py": "tests qa inventory",
    "self_check.py": "health check scripts cli validation",
}


def description(path: Path) -> str:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        return ast.get_docstring(tree) or ""
    except (OSError, UnicodeError, SyntaxError):
        return ""


def catalog(root: Path) -> list[dict[str, object]]:
    results = []
    for path in sorted(root.rglob("*.py"), key=lambda item: item.as_posix().casefold()):
        if any(part in {".git", "__pycache__"} for part in path.relative_to(root).parts):
            continue
        relative = path.relative_to(root).as_posix()
        doc = description(path)
        tags = TAGS.get(path.name, "")
        results.append({"name": relative, "path": relative, "description": doc, "tags": tags, "search": f"{relative} {doc} {tags}".casefold()})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="plain-language need; omit to list all scripts")
    parser.add_argument("--max-results", type=int, default=12)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    items = catalog(root)
    query = " ".join(args.query).casefold().strip()
    expanded = " ".join(ALIASES.get(term, term) for term in re.findall(r"[\w-]+", query))
    terms = [term for term in re.findall(r"[\w-]+", expanded) if len(term) > 1]
    if query:
        ranked = []
        for item in items:
            score = sum(item["search"].count(term) for term in terms)
            if query in item["search"]:
                score += 10
            if any(term in Path(item["name"]).stem.casefold() for term in terms):
                score += 8
            if score:
                ranked.append((score, item))
        items = [item for _, item in sorted(ranked, key=lambda pair: (-pair[0], pair[1]["name"]))]
    else:
        items = sorted(items, key=lambda item: item["name"])
    items = items[: max(1, args.max_results)]
    if args.as_json:
        print(json.dumps({"query": query, "results": [{key: value for key, value in item.items() if key != "search"} for item in items]}, indent=2))
    else:
        print(f"Zana script catalog{': ' + query if query else ''}\n")
        if not items:
            print("No matching helper found. Try broader words such as context, review, web, mobile, marketing, analytics, data, or security.")
        for item in items:
            print(f"{item['name']}: {item['description']}")
            print(f"  run: python {item['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
