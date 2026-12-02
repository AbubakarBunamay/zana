#!/usr/bin/env python3
"""Generate a decision-oriented marketing campaign brief template."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product")
    parser.add_argument("--audience", required=True)
    parser.add_argument("--problem", required=True)
    parser.add_argument("--goal", required=True)
    parser.add_argument("--offer", required=True)
    parser.add_argument("--channel", action="append", default=[])
    parser.add_argument("--budget")
    parser.add_argument("--deadline")
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    channels = args.channel or ["Define primary channel"]
    text = f"""# Campaign brief: {args.product}

## Decision

- Audience: {args.audience}
- Problem / job to be done: {args.problem}
- Offer: {args.offer}
- Goal: {args.goal}
- Deadline: {args.deadline or 'Not set'}
- Budget: {args.budget or 'Not set'}
- Channels: {', '.join(channels)}

## Positioning hypothesis

For **{args.audience}** who struggle with **{args.problem}**, **{args.product}** helps them achieve **[outcome]** because **[credible reason to believe]**. Unlike **[alternative]**, it **[meaningful difference]**.

## Message tests

1. Problem-led: [What painful situation are we naming?]
2. Outcome-led: [What measurable or felt improvement are we promising?]
3. Proof-led: [What evidence makes the promise believable?]

## Measurement plan

- Primary conversion event: [one event]
- Supporting metrics: [reach, qualified visits, activation, retention]
- Attribution window: [define]
- Baseline: [record before launch]
- Stop / revise trigger: [define]

## Evidence and caveats

- Claims requiring sources: [list]
- Assumptions to validate: [list]
- Contrarian evidence or downside case: [list]
- Privacy / compliance constraints: [list]

## Execution

- Owner: [name]
- Creative assets: [list]
- Tracking links: run `strategy/utm_builder.py`
- Review date: [date]
"""
    if args.output:
        output = Path(args.output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        print(f"Wrote campaign brief to {output}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
