# Antigravity M3: Agent & Contributor Instructions

## Project Overview

**Antigravity M3** (`antigravity-m3`) is a native Google Antigravity plugin for designing, auditing, migrating, theming, adapting, and handing off **Material Design 3 (M3)**, **Material You**, and **Material 3 Expressive** interfaces (updated to 2026 official M3, Compose M3 1.5+, Compose Adaptive, Wear Material 3, Flutter M3, Angular Material M3, and semantic Web specs).

It bundles **7 sub-skills** (1 orchestrator + 6 workflows), **4 specialist sub-agents**, **16 progressive-disclosure references**, a **zero-dependency Python CLI** (`scripts/agy-m3` / `scripts/agy-m3.cmd` for `doctor`, WCAG 2.2 `contrast`, OKLCH semantic `tokens` across 6 variants & 7 formats, offline HTML `preview`, and Compose/Wear/Web/Angular/Flutter static `audit` with SARIF/Markdown output), scoped global rules (`rules/AGENTS.md`), and cross-platform installers targeting Google Antigravity (`~/.gemini/config/plugins/antigravity-m3`).

## Repository Structure

```text
material-design-3-ui-skill/
  plugin.json                          # Native Google Antigravity plugin manifest (v2.0.0)
  AGENTS.md                            # Repository contributor instructions (this file)
  CITATION.cff                         # Citation metadata
  SECURITY.md                          # Security & vulnerability disclosure policy
  .agents/
    skills.json                        # Workspace skill discovery for local development
  assets/
    logo.svg                           # Square 128x128 plugin icon
  rules/
    AGENTS.md                          # Scoped always-on plugin rule when installed
  scripts/                             # Zero-dependency pure-Python 3.10+ M3 CLI & launchers
    agy-m3                             # POSIX Bash launcher
    agy-m3.cmd                         # Windows pure-ASCII batch launcher
    m3_cli.py                          # Unified CLI (doctor, contrast, tokens, preview, audit)
    m3_tokens.py                       # OKLCH 44-role token engine (6 variants, 7 formats) & WCAG 2.2 math
    m3_preview.py                      # Offline standalone HTML token & contrast visual specimen
    m3_audit.py                        # Static Compose/Wear/Web/Angular/Flutter auditor + SARIF/MD
  skills/                              # 7 sub-skills (real directories, zero symlinks)
    m3/
      SKILL.md                         # Orchestrator hub & core M3 decision engine
      references/                      # 16 progressive-disclosure 2026 M3 reference guides
    m3-design/SKILL.md                 # End-to-end screen, flow, component & expressive design
    m3-audit/SKILL.md                  # Static agy-m3 audit + parallel review + optional live check
    m3-tokens/SKILL.md                 # Semantic color/type/shape/spring tokens, 7 formats & HTML preview
    m3-adaptive/SKILL.md               # Window size classes, Compose Adaptive scaffolds & navigation
    m3-handoff/SKILL.md                # 9-section Figma & developer handoff (Compose/Wear/Flutter/Web)
    m3-migrate/SKILL.md                # Staged M2 -> M3 & Expressive migration workflow
  agents/                              # 4 native read-only Antigravity subagents (no edit_file/write_file)
    m3-architect.md                    # IA, component semantics & adaptive layout specialist
    m3-tokens.md                       # Semantic tokens, contrast tiers & spring motion specialist
    m3-a11y.md                         # Accessibility release-gate specialist
    m3-auditor.md                      # Anti-pattern, M2-leakage, expressive restraint & scorer
  tests/
    validate_plugin.py                 # Zero-dependency schema, link, script & functional validator
    fixtures/                          # Golden Compose, Wear, Web, Angular & Flutter audit fixtures
    cases/                             # 11 behavioral evaluation fixtures
  install.sh / uninstall.sh            # Linux / macOS Antigravity plugin installer/uninstaller
  install.ps1 / uninstall.ps1          # Windows pure-ASCII PowerShell installer/uninstaller
```

## Validation Commands

Run before committing changes:

```bash
# 1. Static plugin schema, link, count, guardrail & CLI functional test suite
python3 tests/validate_plugin.py

# 2. Zero-dependency runtime health check
./scripts/agy-m3 doctor

# 3. Native Antigravity plugin validation (when agy CLI is installed)
agy plugin validate .

# 4. Shell syntax check
bash -n install.sh uninstall.sh scripts/agy-m3
```

## Canonical Conventions

- **Google Antigravity Exclusive**: Keep `plugin.json` strictly at the repository root using only supported Antigravity top-level fields. Do not add foreign harness manifests (`.claude-plugin`, `.codex`, `.opencode`, `commands/`).
- **Zero Symlinks**: Keep all `skills/*`, `agents/*`, `rules/*`, `assets/*`, and `scripts/*` entries as real directories and files for clean Windows/macOS/Linux installs.
- **Single Source of Truth for References**: All 16 M3 reference files live strictly under `skills/m3/references/` and are validated across every skill and subagent by `tests/validate_plugin.py`.
- **Zero External Python Dependencies**: Everything under `scripts/` must use Python 3.10+ standard library exclusively.
- **Rule Budget**: Keep both `AGENTS.md` and `rules/AGENTS.md` plain Markdown (no YAML frontmatter) and well under Antigravity's `24,000`-byte per-file rule cap.
- **Pure ASCII Windows Scripts**: Keep `install.ps1`, `uninstall.ps1`, and `scripts/agy-m3.cmd` strictly 7-bit ASCII for Windows PowerShell 5.1 / cmd.exe compatibility.
