# Changelog

All notable changes to this project are documented here.

The project follows semantic versioning for changes to the plugin's operational behavior and schema.

## [2.0.0] - 2026-12-13

### Added

- Native Google Antigravity plugin manifest (`plugin.json`) for `antigravity-m3` ("Antigravity M3") with `assets/logo.svg`, `.agents/skills.json`, `CITATION.cff`, and `SECURITY.md`.
- Modular 7-skill architecture under `skills/` (`m3`, `m3-design`, `m3-audit`, `m3-tokens`, `m3-adaptive`, `m3-handoff`, `m3-migrate`) with all 16 progressive-disclosure references under `skills/m3/references/` (including `migration.md`, `wear-os.md`, and `flutter-and-web.md`).
- 4 read-only native Antigravity specialist sub-agents under `agents/` (`m3-architect`, `m3-tokens`, `m3-a11y`, `m3-auditor`).
- Zero-dependency pure-Python 3.10+ CLI under `scripts/` (`agy-m3`, `agy-m3.cmd`, `m3_cli.py`, `m3_tokens.py`, `m3_preview.py`, `m3_audit.py`) providing:
  - `agy-m3 doctor` for plugin health diagnostics,
  - `agy-m3 contrast` for exact WCAG 2.2 luminance contrast computation with alpha compositing (`#HEX`, `rgb()`/`rgba()`, `hsl()`, `oklch()`, CSS named colors, Compose `0xAARRGGBB`) and `--level aa|aa-large|aaa` gating,
  - `agy-m3 tokens` for OKLCH-derived, contrast-verified 44-role M3 semantic tokens across 6 dynamic scheme variants (`tonal-spot`, `expressive`, `vibrant`, `neutral`, `monochrome`, `fidelity`), 3 contrast tiers, and 7 export formats (`css`, `compose`, `tailwind`, `dtcg`, `angular`, `flutter`, `json`),
  - `agy-m3 preview` for generating standalone offline HTML token & WCAG contrast visual specimens,
  - `agy-m3 audit` for balanced-parser static linting across Jetpack Compose, Wear OS, Web, Angular Material, Flutter, and build manifests with `text`, `json`, OASIS SARIF v2.1.0 (`--format sarif`), and Markdown (`--format md`) reports, `.m3auditignore`, and inline `m3-audit-ignore` suppressions.
- Scoped global plugin rule (`rules/AGENTS.md`) and repository contributor guide (`AGENTS.md`).
- 5 new behavioral evaluation fixtures (`07`–`11`) and golden multi-platform static audit fixtures (`tests/fixtures/`).
- Comprehensive static + functional validator (`tests/validate_plugin.py`) enforcing Antigravity schema compliance, cross-skill/subagent link validation, Python 3.10 AST compatibility, count/version triangulation, README synchronization, rule budgets, pure-ASCII Windows scripts, zero symlinks, golden audit fixtures, and CLI unit tests.

### Changed

- Updated all Material Design 3 references and skills to 2026 official specs: physics-based spring motion (`MotionScheme.expressive()` / `standard()`, spatial vs critically damped effects springs), 44 color roles (Fixed Accent, Inverse, Scrim), Standard/Medium/High contrast tiers, state-layer opacity tokens (`0.08`/`0.10`/`0.10`/`0.16`), 30-style Baseline + Emphasized typography, 35-shape library & shape morphing, Connected Button Groups, Split Button, Floating Toolbar, FAB Menu, Loading Indicator, wavy progress indicators, Compose M3 1.5+ & Compose Adaptive APIs, Compose Material 2 deprecation, and transparent `@material/web` maintenance guidance.
- Converted the repository exclusively into a native Google Antigravity plugin (`~/.gemini/config/plugins/antigravity-m3`), replacing the legacy 7-agent loose-skill installers with clean Antigravity plugin installers (`install.sh`, `install.ps1`, `uninstall.sh`, `uninstall.ps1`).
- Moved the reference guides into `skills/m3/references/` as the single canonical source of truth (expanded to 16 guides).

### Removed

- Legacy root `SKILL.md`, `skill-files.txt`, and `tests/validate_skill.py`.

## [1.1.1] - 2026-10-01

### Changed

- Clarified product and component decision steps in `SKILL.md` for easier scanning.
- Hardened both installers against unsafe or symlinked package paths.
- Handled CRLF and commented manifests in the Bash installer and corrected forced symlink-to-copy updates.

## [1.1.0] - 2026-08-17

### Added

- Progressive-disclosure `references/` architecture.
- Dedicated references for color, typography, shape/elevation, spacing/layout, component selection, navigation, forms/input, feedback/overlays, adaptive design, accessibility, motion, M3 Expressive, and anti-patterns.
- Explicit reference-routing table in `SKILL.md`.
- Eight-category UI self-audit with approval guardrails.
- `skill-files.txt` package manifest for cross-agent installation.
- Behavioral evaluation cases under `tests/cases/`.
- Static repository/skill validator.
- GitHub Actions validation workflow.

### Changed

- Refactored `SKILL.md` from a monolithic reference into a smaller operational decision engine.
- Version-sensitive implementation guidance now avoids hardcoding library versions unless verified.
- Cross-agent installers now distribute the complete skill package, including referenced files, rather than only `SKILL.md`.
- README installation and architecture documentation updated for the v1.1 package.

## [1.0.0] - 2026-08-17

### Added

- Initial Material Design 3 UI/UX `SKILL.md`.
- Material You and Material 3 Expressive guidance.
- Component, adaptive, accessibility, motion, and anti-pattern rules.
- Cross-platform Bash and PowerShell installers/uninstallers.
- README, MIT License, contributing guide, issue templates, and pull-request template.
