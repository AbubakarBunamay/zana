# Zana agent guidance

Zana is a public, reusable toolbox of small, dependency-free Python utilities for AI agents. It exists so agents can use a tested local helper instead of recreating the same script during every task.

Helpers are organized by purpose in `agent/`, `audits/`, `code/`, `data/`, `analytics/`, `project/`, and `strategy/`. Keep `script_catalog.py` and `self_check.py` at the repository root as the standard discovery and validation entry points.

## Required behavior

Before writing a new utility script:

1. Read the repository README for available capabilities.
2. Run `python script_catalog.py "plain-language description of the need"`.
3. Inspect the matching helper's `--help` output and source when needed.
4. Run the existing helper and use its bounded output.
5. Create a new script only when Zana does not already cover the recurring need.

When adding a new helper, keep it standard-library-only unless there is a strong reason otherwise. Give it safe defaults, bounded output, clear `--help` text, and read-only behavior unless an explicit output path or apply flag is supplied. Update the README catalog, add searchable tags in `script_catalog.py`, and run `python self_check.py`.

## Public-repository safety

Never add personal filesystem paths, private project contents, credentials, API keys, access tokens, local usernames, private URLs, or machine-specific configuration to this repository. Use placeholders such as `/path/to/zana` and `/path/to/project` in documentation. Keep example output synthetic and inspect generated context before sharing it with an agent.

## Working principle

> Check Zana before recreating a tool.

Zana is intentionally agent-neutral: Codex, Claude Code, Hermes, Cursor, and other shell-capable agents may use the scripts directly from a local clone.

## Repository

The public repository is available at https://github.com/abubakarbunamay/zana.
