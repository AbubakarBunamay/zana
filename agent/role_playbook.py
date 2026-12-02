#!/usr/bin/env python3
"""Print a compact operating playbook for an agent acting in a project role."""
from __future__ import annotations

import argparse
import json

PLAYBOOKS = {
    "engineer": {
        "objective": "Make the smallest correct change, preserve invariants, and leave evidence.",
        "inspect": ["project/project_detect.py", "agent/agent_context.py", "project/file_rank.py", "code/dependency_report.py", "code/test_inventory.py"],
        "produce": ["implementation", "tests or verification evidence", "agent/changed_context.py handoff", "remaining risks"],
        "checks": ["syntax/type/lint checks", "focused tests", "integration path", "secret and dependency review"],
        "risks": ["hidden coupling", "auth assumptions", "data migration", "rollout and backwards compatibility"],
    },
    "product": {
        "objective": "Turn an ambiguous request into a prioritized, testable outcome.",
        "inspect": ["agent/agent_context.py", "project/project_detect.py", "agent/context_audit.py", "code/test_inventory.py"],
        "produce": ["problem statement", "user stories", "acceptance criteria", "non-goals", "decision log"],
        "checks": ["who is the user", "what behavior changes", "how success is measured", "what is deliberately excluded"],
        "risks": ["solution-first thinking", "unmeasurable scope", "conflicting stakeholders", "unvalidated assumptions"],
    },
    "marketing": {
        "objective": "Create a credible, measurable path from audience problem to qualified action.",
        "inspect": ["project/project_detect.py", "audits/seo_audit.py", "strategy/campaign_brief.py", "strategy/utm_builder.py", "strategy/decision_matrix.py"],
        "produce": ["audience and positioning", "offer and message", "channel plan", "creative variants", "measurement plan"],
        "checks": ["source every market claim", "separate facts from assumptions", "define conversion event", "name the downside case"],
        "risks": ["unsupported claims", "vanity metrics", "channel mismatch", "unclear attribution", "compliance or privacy issues"],
    },
    "analyst": {
        "objective": "Turn raw data into a decision with transparent definitions and caveats.",
        "inspect": ["data/csv_profile.py", "data/jsonl_profile.py", "analytics/kpi_report.py", "analytics/funnel_report.py", "analytics/cohort_retention.py"],
        "produce": ["metric definitions", "data-quality notes", "analysis", "uncertainty", "recommendation"],
        "checks": ["row counts and missingness", "denominator and cohort definition", "time window", "selection bias", "counterexample"],
        "risks": ["metric leakage", "survivorship bias", "small samples", "confusing correlation with causation"],
    },
    "researcher": {
        "objective": "Collect decision-relevant evidence, not an unranked pile of links.",
        "inspect": ["strategy/source_register.py", "strategy/decision_matrix.py", "agent/context_pack.py", "agent/token_estimate.py"],
        "produce": ["question and scope", "source register", "key findings", "contrarian evidence", "recommendation"],
        "checks": ["date and provenance", "primary vs secondary source", "fact vs inference", "missing evidence", "confidence"],
        "risks": ["marketing claims treated as facts", "stale evidence", "confirmation bias", "false precision"],
    },
    "qa": {
        "objective": "Find the highest-risk failures before users do, with reproducible evidence.",
        "inspect": ["code/test_inventory.py", "code/api_inventory.py", "audits/webapp_audit.py", "audits/mobile_app_audit.py", "audits/secret_scan.py"],
        "produce": ["risk-based test matrix", "reproduction steps", "expected vs actual", "severity and scope"],
        "checks": ["happy path", "validation", "permissions", "failure and retry", "device/browser variation", "accessibility"],
        "risks": ["testing only the happy path", "unreproducible reports", "missing authorization cases", "flaky evidence"],
    },
    "launch": {
        "objective": "Make the release observable, reversible, and understandable to users and operators.",
        "inspect": ["project/project_detect.py", "audits/secret_scan.py", "code/dependency_report.py", "strategy/risk_register.py", "strategy/campaign_brief.py"],
        "produce": ["release checklist", "rollback trigger", "monitoring plan", "support notes", "launch message"],
        "checks": ["migration safety", "feature flag or rollback", "error monitoring", "privacy/security", "success window"],
        "risks": ["irreversible changes", "silent failures", "unowned alerts", "message/behavior mismatch"],
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=sorted(PLAYBOOKS))
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()
    playbook = PLAYBOOKS[args.role]
    if args.format == "json":
        print(json.dumps({"role": args.role, **playbook}, indent=2))
        return 0
    print(f"# Agent role: {args.role}\n\n{playbook['objective']}\n")
    for key, title in (("inspect", "Inspect first"), ("produce", "Produce"), ("checks", "Quality checks"), ("risks", "Watch for")):
        print(f"## {title}\n")
        for item in playbook[key]:
            print(f"- {item}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
