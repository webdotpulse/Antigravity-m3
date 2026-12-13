<p align="center">
  <img src="assets/logo.svg" width="96" height="96" alt="Antigravity M3 logo" />
</p>

<h1 align="center">Antigravity M3</h1>

<p align="center">
  <b>Native Material Design 3 (M3), Material You &amp; Material 3 Expressive UI/UX plugin for Google Antigravity.</b><br />
  7 sub-skills, 4 specialist sub-agents, 16 progressive-disclosure references, scoped plugin rules, and a zero-dependency Python CLI for deterministic WCAG contrast, multi-target semantic tokens, offline HTML token previews, and static Compose/Wear/Web/Angular/Flutter M3 linting.
</p>

<p align="center">
  <a href="https://m3.material.io/"><img src="https://img.shields.io/badge/Material_Design-3_Expressive-6750A4?style=flat-square&logo=materialdesign&logoColor=white" alt="Material Design 3 Expressive" /></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/plugin-v2.0.0-1f6feb?style=flat-square" alt="Plugin Version v2.0.0" /></a>
  <a href="plugin.json"><img src="https://img.shields.io/badge/Google_Antigravity-Native_Plugin-4F378B?style=flat-square" alt="Google Antigravity Native Plugin" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0f9d58?style=flat-square" alt="MIT License" /></a>
</p>

---

**Antigravity M3** (`antigravity-m3`) brings a complete **2026 Material Design 3 & M3 Expressive decision system** natively into **Google Antigravity** alongside [Antigravity UI](https://github.com/webdotpulse/Antigravity-ui), [Antigravity Security](https://github.com/webdotpulse/Antigravity-security), and [Antigravity SEO](https://github.com/webdotpulse/Antigravity-seo).

Create interfaces that **behave like Material Design 3**—not interfaces that merely look rounded or "Google-like."

```text
User goal -> Information architecture -> Hierarchy -> Adaptive layout -> Semantic tokens -> Components -> States & interaction -> Spring motion -> Accessibility -> Visual expression
```

---

## Highlights

- **Native Google Antigravity Plugin (`antigravity-m3`)**: Root `plugin.json`, `.agents/skills.json`, square `assets/logo.svg`, scoped `rules/AGENTS.md` (governs M3 tasks without imposing M3 on non-M3 projects), 7 sub-skills, and 4 read-only specialist sub-agents.
- **Up to Date With 2026 M3 & M3 Expressive Specs**:
  - **Color & States**: All 44 semantic color roles (including `primaryFixed*` / `secondaryFixed*` / `tertiaryFixed*`, `inverseSurface` / `inverseOnSurface` / `inversePrimary`, and `scrim`), 6 dynamic scheme variants (`tonal-spot`, `expressive`, `vibrant`, `neutral`, `monochrome`, `fidelity`), user-controlled **Standard / Medium / High contrast tiers**, and official **state-layer opacity tokens** (`0.08` hover, `0.10` focus/pressed, `0.16` dragged).
  - **Typography & Shapes**: **30-style type scale** (15 Baseline + 15 Emphasized + script-height scaling), named corner scale (`None`–`Full`), **35-shape Material Shape Library**, and state-driven **shape morphing**.
  - **Spring Physics Motion**: `MotionScheme.expressive()` vs. `MotionScheme.standard()` separating bouncy **Spatial springs** from critically damped (`damping = 1.0`) **Effects springs**.
  - **Modern Components & Platforms**: `SplitButton`, **Connected Button Groups** (replacing legacy segmented buttons), `FloatingToolbar`, `FAB menu` (strictly from a standard FAB), `LoadingIndicator` (`< 5s` waits), wavy progress indicators, **Compose M3 1.5+** & **Compose Adaptive** (`currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`, `SupportingPaneScaffold`), **Wear OS Material 3** (`androidx.wear.compose.material3`, `TransformingLazyColumn`, `EdgeButton`), **Flutter Material 3**, **Angular Material M3**, Tailwind CSS v4 `@theme` bindings, W3C DTCG tokens, deprecated Material 2 migration, and transparent `@material/web` maintenance guidance.
- **Zero-Dependency Pure-Python CLI (`scripts/agy-m3`)**:
  - `agy-m3 contrast` — exact WCAG 2.2 luminance contrast (with alpha compositing) for `#HEX`, `rgb()`/`rgba()`, `hsl()`, `oklch()`, CSS named colors, and Compose `0xAARRGGBB`, plus `--level aa|aa-large|aaa` CI gating.
  - `agy-m3 tokens` — OKLCH perceptual 44-role M3 token generator across **6 dynamic scheme variants** and **7 export formats** (`css`, `compose`, `tailwind`, `dtcg`, `angular`, `flutter`, `json`) across light, dark, and Standard / Medium / High contrast tiers with deterministic contrast verification.
  - `agy-m3 preview` — standalone offline HTML visual token specimen with interactive Light/Dark and Standard/Medium/High toggles, live WCAG badges, state layers, 30-style type table, corner scale, and spring physics.
  - `agy-m3 audit` — balanced-parser static linter for Jetpack Compose, Wear OS, Web, Angular Material, Flutter, and build manifests (`build.gradle(.kts)`, `libs.versions.toml`, `package.json`, `pubspec.yaml`) with `text`, `json`, **OASIS SARIF v2.1.0** (`--format sarif`), and **Markdown** (`--format md`) reports, `.m3auditignore`, and inline `m3-audit-ignore` suppressions.
  - `agy-m3 doctor` — verifies runtime, manifest, skills, sub-agents, references, and rule budgets.
- **Parallel Multi-Agent Audits & 8-Category Release Gate**: Fans out across `m3-architect`, `m3-tokens`, `m3-a11y`, and `m3-auditor` via `run_workflow` or `invoke_subagent`. Any `0` in **component semantics**, **states & feedback**, or **accessibility** blocks approval.

---

## Installation

### Requirements

- **Google Antigravity** (App, IDE, or `agy` CLI)
- **Python 3.10+** (standard library only; zero external `pip` packages required)
- **Git** (for remote clone installation)

### Option 1: Clone and install via `install.sh` / `install.ps1` (Recommended)

**Linux & macOS:**

```bash
git clone --depth 1 https://github.com/webdotpulse/material-design-3-ui-skill.git
bash material-design-3-ui-skill/install.sh
```

**Windows (PowerShell):**

```powershell
git clone --depth 1 https://github.com/webdotpulse/material-design-3-ui-skill.git
powershell -ExecutionPolicy Bypass -File material-design-3-ui-skill\install.ps1
```

**One-line remote install** (once tag `v2.0.0` is published; override with `AGY_M3_TAG=main` for branch HEAD):

```bash
curl -fsSL https://raw.githubusercontent.com/webdotpulse/material-design-3-ui-skill/main/install.sh | bash
```

```powershell
irm https://raw.githubusercontent.com/webdotpulse/material-design-3-ui-skill/main/install.ps1 | iex
```

**Contributor symlink mode (local clone):**

```bash
bash install.sh --link
```

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1 -Link
```

This installs the plugin bundle into `~/.gemini/config/plugins/antigravity-m3`, runs `agy-m3 doctor`, and validates it via `agy plugin validate` when the `agy` CLI is available.

### Option 2: Install via Antigravity CLI (`agy`)

```bash
agy plugin install /path/to/material-design-3-ui-skill
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 doctor
```

### Uninstall

```bash
bash uninstall.sh
```

```powershell
powershell -ExecutionPolicy Bypass -File uninstall.ps1
```

Or manage the plugin directly inside Google Antigravity at `customization://antigravity-m3`.

---

## Quick Start Commands

| Command | Skill / Tool | Purpose |
| :--- | :--- | :--- |
| `/m3` | `m3` | Main Material Design 3 orchestrator hub and end-to-end decision engine |
| `/m3 design` | `m3-design` | Screen & flow design, semantic component selection, states, spring motion & optional M3 Expressive |
| `/m3 audit` | `m3-audit` + `agy-m3 audit` | Static Compose/Wear/Web/Angular/Flutter linting (`text`/`json`/`sarif`/`md`) + parallel multi-agent review, optional live verification & 8-category Self-Audit |
| `/m3 tokens` | `m3-tokens` + `agy-m3 tokens` / `preview` | 44-role colors (6 variants, 3 contrast tiers), 30-style typography, shape, 7 formats, WCAG math & offline HTML preview |
| `/m3 adaptive` | `m3-adaptive` | Window size classes (`Compact` through `Extra large`), Compose Adaptive scaffolds, navigation, Wear OS & insets |
| `/m3 handoff` | `m3-handoff` | Reproducible 9-section developer & Figma handoff specs (Compose M3 1.5+, Adaptive, Wear OS, Flutter, Angular, Web) |
| `/m3 migrate` | `m3-migrate` + `agy-m3 audit` | Staged Material 2 -> Material 3 & Expressive migration across Compose, Wear OS, MDC-Web, Angular, and Flutter |
| `/m3 doctor` | `agy-m3 doctor` | Verify Python runtime, plugin manifest, skills, sub-agents, references & rules |

### Direct CLI Usage (`agy-m3`)

```bash
# Check plugin health
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 doctor

# Deterministically verify any foreground/background contrast pair (supports alpha compositing)
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 contrast --fg "rgba(0,0,0,0.65)" --bg "#FFFFFF" --level aa

# Generate contrast-verified 44-role M3 semantic tokens (css | compose | tailwind | dtcg | angular | flutter | json)
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 tokens --seed "#006874" --variant tonal-spot --format css --out m3-tokens.css
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 tokens --seed "#006874" --variant expressive --format compose --contrast high
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 tokens --seed "#006874" --format dtcg --out m3.tokens.json
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 tokens --seed "#006874" --format tailwind --out m3-tailwind.css

# Generate a standalone offline HTML token specimen
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 preview --seed "#006874" --variant expressive --out m3-preview.html

# Statically audit a Compose, Wear OS, Web, Angular, or Flutter codebase (text | json | sarif | md)
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 audit . --format sarif --out m3-audit.sarif
~/.gemini/config/plugins/antigravity-m3/scripts/agy-m3 audit . --format md --out M3_AUDIT.md
```

### Specialist Sub-Agents

| Sub-Agent | Responsibility |
| :--- | :--- |
| `m3-architect` | Information architecture, adaptive window size classes, Compose Adaptive scaffolds, navigation & component semantics |
| `m3-tokens` | 44-role colors, contrast tiers, state layers, 30-style type, corner/35-shape scale, springs & deterministic contrast |
| `m3-a11y` | 10-point accessibility release-gate specialist (targets, contrast, focus/keyboard, names, scaling, RTL, reduced motion) |
| `m3-auditor` | `agy-m3 audit`, fake-Material & legacy M2 anti-pattern auditor, expressive restraint & strict 8-category scorer |

---

## Architecture

```text
.
├── plugin.json                        # Native Google Antigravity plugin manifest (v2.0.0)
├── AGENTS.md                          # Contributor & repository agent instructions
├── CITATION.cff                       # Citation metadata
├── SECURITY.md                        # Security & disclosure policy
├── .agents/
│   └── skills.json                    # Local workspace skill discovery
├── assets/
│   └── logo.svg                       # Square 128x128 plugin icon
├── rules/
│   └── AGENTS.md                      # Scoped always-on plugin rule
├── scripts/                           # Zero-dependency pure-Python 3.10+ M3 CLI
│   ├── agy-m3                         # POSIX Bash launcher
│   ├── agy-m3.cmd                     # Windows pure-ASCII batch launcher
│   ├── m3_cli.py                      # Unified CLI (doctor, contrast, tokens, preview, audit)
│   ├── m3_tokens.py                   # OKLCH 44-role token engine (6 variants, 7 formats) & WCAG 2.2 math
│   ├── m3_preview.py                  # Offline standalone HTML token & contrast visual specimen
│   └── m3_audit.py                    # Static Compose/Wear/Web/Angular/Flutter auditor + SARIF/MD
├── skills/
│   ├── m3/
│   │   ├── SKILL.md                   # Orchestrator hub & core M3 decision engine
│   │   └── references/                # 16 progressive-disclosure 2026 M3 reference guides
│   ├── m3-design/SKILL.md
│   ├── m3-audit/SKILL.md
│   ├── m3-tokens/SKILL.md
│   ├── m3-adaptive/SKILL.md
│   ├── m3-handoff/SKILL.md
│   └── m3-migrate/SKILL.md
├── agents/
│   ├── m3-architect.md
│   ├── m3-tokens.md
│   ├── m3-a11y.md
│   └── m3-auditor.md
├── tests/
│   ├── validate_plugin.py             # Schema, link, count, guardrail, fixture & CLI test suite
│   ├── fixtures/                      # Golden Compose, Wear, Web, Angular & Flutter audit fixtures
│   └── cases/                         # 11 behavioral evaluation fixtures
├── install.sh / uninstall.sh          # Linux / macOS plugin installer & uninstaller
└── install.ps1 / uninstall.ps1        # Windows pure-ASCII PowerShell installer & uninstaller
```

---

## Testing & validation

```bash
python3 tests/validate_plugin.py
./scripts/agy-m3 doctor
agy plugin validate .
bash -n install.sh uninstall.sh scripts/agy-m3
```

`tests/validate_plugin.py` checks `plugin.json` schema compliance, skill/agent/reference/script counts across `plugin.json`, `README.md`, and disk, version triangulation (`plugin.json`, `CITATION.cff`, all `skills/*/SKILL.md`, `install.sh`, `install.ps1`, `CHANGELOG.md`), every cross-skill and sub-agent reference link, core M3 guardrails, Python 3.10 AST compatibility, rule budgets, pure-ASCII Windows scripts, zero symlinks, realistic multi-platform golden audit fixtures (`tests/fixtures/`), and functional unit tests covering `agy-m3 contrast` (incl. alpha compositing), 44-role token generation across all 6 variants × 3 contrast tiers × 7 export formats, offline HTML preview generation, and SARIF/Markdown static auditing.

---

## Source of truth

This plugin is grounded in official Material Design and Android documentation:

- [Material Design 3](https://m3.material.io/)
- [Material 3 Components](https://m3.material.io/components)
- [Material 3 Color Roles](https://m3.material.io/styles/color/roles)
- [Material 3 Typography](https://m3.material.io/styles/typography/overview)
- [Material 3 Motion & Spring Physics](https://m3.material.io/styles/motion/overview)
- [Material Design Tokens](https://m3.material.io/foundations/design-tokens/overview)
- [Material Usability & Accessibility](https://m3.material.io/foundations/usability)
- [Material 3 Expressive](https://m3.material.io/blog/building-with-m3-expressive)
- [Material 3 in Jetpack Compose](https://developer.android.com/develop/ui/compose/designsystems/material3)
- [Adaptive Window Size Classes](https://developer.android.com/develop/adaptive-apps/guides/use-window-size-classes)
- [Canonical Adaptive Layouts](https://developer.android.com/develop/adaptive-apps/guides/canonical-layouts)

When this plugin and the current official specification disagree, **the current official specification wins**.

---

## License & Disclaimer

Released under the [MIT License](LICENSE). See [SECURITY.md](SECURITY.md) for security policy and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines. Maintained by **[webdotpulse](https://github.com/webdotpulse)** for Google Antigravity.

This is an **unofficial community project** and is not affiliated with, endorsed by, or sponsored by Google. Material Design, Material You, Android, and related names are trademarks of their respective owners.
