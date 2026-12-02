# Zana

> Reusable local tools for capable AI agents.

**Zana** is Swahili for “tool.” This is a dependency-free collection of small Python utilities that agents can use for recurring project, engineering, research, marketing, analytics, and data tasks instead of recreating the same scripts from scratch.

Zana focuses on compact outputs, safe defaults, and reusable workflows. The utilities use Python's standard library and run with Python 3.10+.

## What Zana is for

Use Zana when an agent needs to inspect a project, prepare bounded context, analyze a change, audit a web or mobile app, structure research, review metrics, or perform a careful local data task. Each helper is intended to do one repeatable job and produce output that is easier to inspect and pass forward than a full repository dump.

The main idea is to reduce context and token consumption by giving agents reusable helpers they can pick up as needed, rather than repeatedly recreating scripts that already exist.

## Layout

Helpers are grouped by the kind of work they support:

- `agent/` — context preparation, handoffs, role playbooks, and token-aware helpers.
- `audits/` — web, mobile, SEO, security, archive, and documentation checks.
- `code/` — Python, API, dependency, test, and code-maintenance utilities.
- `data/` — CSV, JSON, and JSONL inspection and selection utilities.
- `analytics/` — KPI, funnel, experiment, and cohort analysis.
- `project/` — repository orientation, file discovery, Git, and search utilities.
- `strategy/` — marketing, research, decision, risk, and attribution utilities.

The root `script_catalog.py` and `self_check.py` files are the main discovery and health-check entry points.

## AI/project workflow

- **`project/repo_brief.py`** — bounded file inventory, guidance/manifests, Git branch and worktree status; does not dump file contents.
- **`agent/agent_context.py`** — creates a bounded, secret-aware Markdown bundle from project guidance, manifests, inventory, and Git status. This is the best default handoff for a new agent.
- **`agent/changed_context.py`** — assembles a bounded diff plus changed-file contents for code review. It includes untracked files, skips obvious secret files, and redacts common token-shaped values.
- **`project/git_context.py`** — compact status, diff stats, and bounded unstaged diff for review. Read-only.
- **`project/search_text.py`** — line-numbered search across common source/doc files; skips common generated/vendor folders and caps results.
- **`agent/context_pack.py`** — combines explicitly selected files with a total character budget. Skips obvious secret file names and best-effort redacts common credential assignments/token patterns. **This is not a security guarantee**; inspect the result before sharing, and do not pass sensitive files.
- **`agent/token_estimate.py`** — rough characters/words/token estimate; not model-exact.
- **`script_catalog.py`** — searches Zana by plain-language need and tells an agent which helper to run.
- **`agent/chunk_text.py`** — emits bounded, line-aware chunks of a text file while refusing secret-looking paths by default.
- **`project/file_inventory.py`** — summarizes extensions, counts, total bytes and largest files without reading contents; scans at most 5,000 files by default (`--max-files` to adjust).
- **`project/tree_view.py`** — bounded directory tree (depth and entry limits) for quick orientation.
- **`audits/check_markdown_links.py`** — checks local relative Markdown links without network access; does not validate fragment anchors.

### Code intelligence and maintenance

- **`code/python_symbols.py`** — extracts Python imports, classes, functions, line ranges, and syntax errors using the AST; it never imports project code.
- **`code/dependency_report.py`** — compares observed Python imports with declared dependencies and reports whether external packages are installed; it never installs anything.
- **`code/check_python.py`** — parses every Python file for syntax errors without importing or writing bytecode.
- **`self_check.py`** — runs syntax and `--help` smoke checks across Zana; useful after adding or editing scripts.
- **`audits/secret_scan.py`** — reports likely secret-bearing paths and token-shaped content without printing values; returns exit code 1 when findings exist.
- **`code/todo_report.py`** — finds TODO/FIXME/HACK/XXX markers with counts and line numbers.
- **`agent/markdown_outline.py`** — turns one or more Markdown files into a compact heading outline.
- **`project/file_hash.py`** — emits SHA-256 hashes for files or a bounded directory manifest.
- **`project/file_rank.py`** — ranks likely-relevant files for a natural-language intent, so an agent can inspect the top few files instead of reading the whole tree.
- **`code/python_import_graph.py`** — emits local Python import relationships as text or Mermaid without importing project code.
- **`code/python_complexity.py`** — reports simple function complexity, statement count, line count, and nesting depth.
- **`code/unused_imports.py`** — finds likely unused imports using a conservative AST heuristic; it never edits files.
- **`agent/context_audit.py`** — audits AGENTS/CLAUDE/GEMINI/README-style guidance for rough token cost, age, and broken local links.
- **`code/test_inventory.py`** — inventories test-like files and Python test symbols without executing tests.

### Agent roles and project surfaces

- **`project/project_detect.py`** — detects likely web, mobile, Python/backend, API, data, marketing, and documentation surfaces and suggests the next checks.
- **`agent/role_playbook.py`** — prints a compact operating contract for engineering, product, marketing, analyst, researcher, QA, or launch work.
- **`agent/handoff_note.py`** — creates a concise Markdown handoff with completed work, remaining work, decisions, files, and risks.
- **`code/api_inventory.py`** — finds likely HTTP, RPC, and GraphQL endpoints without executing application code.
- **`audits/webapp_audit.py`** — fingerprints frontend frameworks, route-like files, environment references, forms, and image-alt gaps.
- **`audits/mobile_app_audit.py`** — fingerprints Android/iOS/Flutter/React Native surfaces, permissions, deep links, and config references.
- **`audits/seo_audit.py`** — checks local HTML/Markdown for title, description, heading, canonical, Open Graph, links, and image-alt signals.

### Structured data

- **`data/json_check.py`** — validates JSON; reports validity or writes formatted/compact output to a separate path (refuses to overwrite its input).
- **`data/jsonl_profile.py`** — streams JSON Lines files and reports malformed rows, key presence, and value types without showing sample values by default.
- **`data/csv_profile.py`** — summarizes row/column counts, missing values, cardinality and a few example values. Samples can contain private data; use locally and review before sharing.

Typical sequence:

```bash
ZANA_DIR=/path/to/zana
python "$ZANA_DIR/agent/agent_context.py" /path/to/project --max-chars 30000
python "$ZANA_DIR/project/repo_brief.py" /path/to/project
python "$ZANA_DIR/project/search_text.py" 'the error text' /path/to/project
python "$ZANA_DIR/project/tree_view.py" /path/to/project --max-depth 3
python "$ZANA_DIR/project/git_context.py" /path/to/project
python "$ZANA_DIR/audits/check_markdown_links.py" /path/to/project
python "$ZANA_DIR/agent/context_pack.py" /path/to/project/README.md /path/to/project/src/relevant.py --max-chars 12000
python "$ZANA_DIR/agent/token_estimate.py" /path/to/context.txt
```

## Data and file utilities

- **`project/find_duplicates.py`** — finds byte-identical files by SHA-256. Read-only; skips common generated folders and scans at most 5,000 files by default (`--max-files`, `--max-groups` adjust limits).
- **`project/batch_rename.py`** — previews straightforward prefix/suffix or substring renames. It makes no changes unless `--apply` is specified, checks collisions, and attempts rollback if a rename fails.
- **`data/json_query.py`** — reads a selected value from JSON using a small `users[0].email`-style path expression.
- **`data/csv_select.py`** — streams selected CSV columns and exact-match rows to stdout without modifying the source.
- **`audits/archive_inventory.py`** — lists ZIP/TAR members and flags traversal-style paths without extracting anything.
- **`project/git_hotspots.py`** — ranks recently changed files from Git history to help agents prioritize likely high-impact areas.

### Marketing, research, and decision support

- **`strategy/campaign_brief.py`** — generates a positioning, message-testing, measurement, and evidence-aware campaign brief.
- **`strategy/utm_builder.py`** — builds consistently encoded UTM URLs without network access.
- **`strategy/source_register.py`** — audits an evidence CSV for missing claims, sources, dates, confidence, and stale references.
- **`strategy/decision_matrix.py`** — calculates weighted option scores from a CSV while reminding the user that assumptions remain judgment calls.
- **`strategy/risk_register.py`** — ranks risks by probability × impact and preserves owner information.

### Analyst workflows

- **`analytics/kpi_report.py`** — summarizes time-series metrics, latest movement, and rolling averages.
- **`analytics/funnel_report.py`** — calculates unique-user funnel counts and conversion rates.
- **`analytics/experiment_report.py`** — compares two groups with descriptive statistics and an approximate interval; it does not claim causality or significance by itself.
- **`analytics/cohort_retention.py`** — calculates simple monthly cohort retention from user activity rows.

## Fast agent recipes

From this folder, set the script path once:

```bash
ZANA_DIR=/path/to/zana
```

When unsure which tool applies:

```bash
python "$ZANA_DIR/script_catalog.py" "I need to inspect API endpoints"
python "$ZANA_DIR/script_catalog.py" "I need to reduce a large document before sharing it"
```

Start work on an unfamiliar project:

```bash
python "$ZANA_DIR/project/project_detect.py" /path/to/project
python "$ZANA_DIR/agent/role_playbook.py" engineer
python "$ZANA_DIR/agent/agent_context.py" /path/to/project --max-chars 30000
python "$ZANA_DIR/project/file_rank.py" 'authentication token refresh' /path/to/project --max-results 10
python "$ZANA_DIR/code/python_symbols.py" /path/to/project --max-files 300
python "$ZANA_DIR/code/python_import_graph.py" /path/to/project --format mermaid
python "$ZANA_DIR/code/dependency_report.py" /path/to/project
python "$ZANA_DIR/agent/context_audit.py" /path/to/project
python "$ZANA_DIR/agent/chunk_text.py" /path/to/project/docs/design.md --max-chars 6000
```

Prepare a review handoff:

```bash
python "$ZANA_DIR/agent/changed_context.py" /path/to/project --max-chars 40000
python "$ZANA_DIR/audits/secret_scan.py" /path/to/project
python "$ZANA_DIR/code/check_python.py" /path/to/project
python "$ZANA_DIR/code/python_complexity.py" /path/to/project --min-complexity 8
python "$ZANA_DIR/code/unused_imports.py" /path/to/project
python "$ZANA_DIR/code/test_inventory.py" /path/to/project
python "$ZANA_DIR/agent/handoff_note.py" 'implement billing retry' --done 'Mapped retry path' --remaining 'Add integration coverage'
```

Audit a web or mobile product:

```bash
python "$ZANA_DIR/audits/webapp_audit.py" /path/to/web-app
python "$ZANA_DIR/audits/mobile_app_audit.py" /path/to/mobile-app
python "$ZANA_DIR/code/api_inventory.py" /path/to/project
python "$ZANA_DIR/audits/seo_audit.py" /path/to/web-app
```

Run an analyst or marketing pass:

```bash
python "$ZANA_DIR/agent/role_playbook.py" analyst
python "$ZANA_DIR/analytics/kpi_report.py" metrics.csv
python "$ZANA_DIR/analytics/funnel_report.py" events.csv --steps visit,signup,activate,pay
python "$ZANA_DIR/analytics/experiment_report.py" experiment.csv
python "$ZANA_DIR/agent/role_playbook.py" marketing
python "$ZANA_DIR/strategy/campaign_brief.py" 'Product' --audience 'Target users' --problem 'Pain' --goal 'Conversion' --offer 'Offer'
python "$ZANA_DIR/strategy/utm_builder.py" https://example.com --source=newsletter --medium=email --campaign=launch
```

Inspect a data or documentation file:

```bash
python "$ZANA_DIR/data/jsonl_profile.py" export.jsonl
python "$ZANA_DIR/data/json_query.py" config.json services[0].url
python "$ZANA_DIR/data/csv_select.py" export.csv --columns id,status --where status=active --limit 20
python "$ZANA_DIR/agent/markdown_outline.py" /path/to/project/docs
python "$ZANA_DIR/data/csv_profile.py" export.csv --sample 2
python "$ZANA_DIR/audits/archive_inventory.py" release.zip
```

All output-producing scripts are bounded where a directory scan could grow large. Write-capable scripts require an explicit output path or `--apply`; inspect generated context before sharing it. Use each script's `--help` for focused examples and safety notes.

Scripts do not upload data or call network services. Actions that write are opt-in and documented. Review each script before using it on important data; Zana is a practical local toolkit, not a substitute for backups or project-specific checks.

## License

Zana is licensed under the [MIT License](LICENSE).
