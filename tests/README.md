# Tests

This directory contains static/functional validation and behavioral evaluation fixtures for the **Antigravity M3** (`antigravity-m3`) plugin.

## Static & functional validation

Run:

```bash
python3 tests/validate_plugin.py
./scripts/agy-m3 doctor
```

And (when the Google Antigravity CLI is installed):

```bash
agy plugin validate .
```

`tests/validate_plugin.py` verifies:

- `plugin.json` schema conformance (allowed Google Antigravity top-level fields, 3 `suggestedPrompts`, SVG logo, author/repo metadata),
- skill, sub-agent, and reference counts match across `plugin.json`, `README.md`, and disk,
- version triangulation across `plugin.json`, `CITATION.cff`, all `skills/*/SKILL.md`, `install.sh`, `install.ps1`, and `CHANGELOG.md`,
- valid YAML frontmatter, orchestrator inventory consistency, and read-only sub-agents (no `edit_file` or `write_file`),
- every progressive-disclosure reference link across `skills/m3/SKILL.md`, all 6 sibling skills (`../m3/references/*.md`), and all 4 sub-agents (`agents/m3-*.md`), with zero orphaned references,
- core Material Design 3 guardrails remain intact,
- `.agents/skills.json`, plain-Markdown `AGENTS.md` / `rules/AGENTS.md` within Antigravity's 24 KB rule cap, zero symlinks, Python 3.10 AST compatibility, and no foreign harness manifests,
- pure 7-bit ASCII Windows scripts (`install.ps1`, `uninstall.ps1`, `scripts/agy-m3.cmd`) and `bash -n` syntax checks on POSIX scripts,
- functional unit tests for `scripts/m3_tokens.py` (WCAG contrast math + alpha compositing + 44-role OKLCH generation across 6 variants × 3 contrast tiers × 7 export formats + `var()` CSS contrast audit), `scripts/m3_preview.py` (offline HTML specimen), and `scripts/m3_audit.py` (realistic golden fixtures under `tests/fixtures/`, balanced Compose parsing, inline suppressions, `.m3auditignore`, SARIF v2.1.0, and Markdown reports),
- presence of all 11 behavioral evaluation cases under `tests/cases/`.

## Golden audit fixtures & behavioral cases

- `tests/fixtures/` contains realistic multi-line Jetpack Compose, Wear OS, Web/CSS, Angular Material, and Flutter fixtures (both intentionally broken and clean) exercised automatically by `tests/validate_plugin.py`.
- `tests/cases/` contains 11 prompt/expectation fixtures for manual or automated agent evaluation, including M3 Expressive spring physics & modern components (`07`), Fixed/Inverse color roles & contrast tiers (`08`), Compose M3 1.5 Adaptive vs. Web handoff (`09`), Material 2 -> Material 3 migration (`10`), and Wear OS & Flutter M3 (`11`).

A behavioral run should be considered a regression when an updated skill or sub-agent begins producing one of the listed failure signals.
