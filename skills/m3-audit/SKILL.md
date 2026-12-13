---
name: m3-audit
description: "Audit existing screens, Figma specs, design systems, or Jetpack Compose / Web codebases against Material Design 3 (M3) semantics, deprecated Material 2 leakage, anti-patterns, accessibility release requirements, adaptive behavior, and M3 Expressive restraint. Combines deterministic agy-m3 static scanning with parallel m3-* specialist sub-agents and the strict 8-category Self-Audit (0/1/2)."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 UI Audit & Review (`m3-audit`)

**Invocation:** `/m3-audit` or `/m3 audit`

## Reference Files

Load from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- **Always load:** `../m3/references/anti-patterns.md`, `../m3/references/accessibility.md`, `../m3/references/component-selection.md`
- **Load as needed by the audited surface:** `../m3/references/color-system.md`, `../m3/references/typography.md`, `../m3/references/shape-and-elevation.md`, `../m3/references/spacing-and-layout.md`, `../m3/references/navigation.md`, `../m3/references/forms-and-input.md`, `../m3/references/feedback-and-overlays.md`, `../m3/references/adaptive-design.md`, `../m3/references/motion.md`, `../m3/references/m3-expressive.md`, `../m3/references/migration.md`, `../m3/references/wear-os.md`, `../m3/references/flutter-and-web.md`

## Phase 1: Deterministic Static Scan (When Auditing Code)

When auditing a Jetpack Compose, Wear OS, Web, Angular Material, or Flutter codebase, run the zero-dependency static auditor first (substitute `./scripts/agy-m3` inside a local checkout; `scripts\agy-m3.cmd` on native Windows):

```bash
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" audit . --json
# CI & PR exports:
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" audit . --format sarif --out m3-audit.sarif
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" audit . --format md --out M3_AUDIT.md
```

This deterministically scans manifests (`build.gradle(.kts)`, `libs.versions.toml`, `package.json`, `pubspec.yaml`) and source files for deprecated M2 dependencies/imports (Compose, Wear OS, MDC-Web, Angular `mat-legacy-*`, Flutter `useMaterial3: false`), raw color/radius/fontSize literals, missing icon accessible names (`IconButton`, `FAB`, `<md-*-icon-button>`, `<button mat-icon-button>`, icon-only Material Symbols buttons), undersized `< 48.dp` touch targets, fixed `Text` heights, `NavigationBar` overflows (`> 5` items), illegal Extended FAB + FAB menu / Floating toolbar pairings, nested Cards, overshooting effects springs, disabled viewport zoom, missing `:focus-visible` outlines, project-wide missing dark/reduced-motion rules, and `var()`-resolved WCAG 2.2 contrast failures on `--md-sys-color-*` / `--mat-sys-*` tokens. Respect `.m3auditignore` and inline `m3-audit-ignore[: RULE]` comments.

## Phase 2: Parallel Multi-Agent Audit Workflow

For full multi-screen, codebase, or design-system reviews, fan out in parallel across the 4 specialist subagents using Google Antigravity's `run_workflow` (`parallel(...)` + `agent(..., type_name="m3-*")`) or `invoke_subagent`. **Pass the Phase 1 `agy-m3 audit --json` output in each subagent's prompt** so subagents inspect it directly without redundantly re-running the scan:

1. **`m3-architect`** — evaluates task clarity, information hierarchy, adaptive window behavior (`Compact` to `Extra large`, `ListDetailPaneScaffold` / `NavigationSuiteScaffold`), navigation vs action separation, and semantic component choices.
2. **`m3-tokens`** — inspects semantic color roles (incl. Fixed/Inverse/contrast tiers), state layers, 30-style typography, shape scale, tonal vs shadow elevation, and deterministic contrast via `agy-m3 contrast`.
3. **`m3-a11y`** — enforces the 10-point accessibility release gate (touch targets, deterministic contrast, accessible names, focus/keyboard, semantics, non-color states, 200% scaling, localization/RTL, reduced motion, error recovery).
4. **`m3-auditor`** — inspects `agy-m3 audit` findings, flags fake-Material & legacy M2 shortcuts, verifies M3 Expressive restraint (incl. spatial vs critically damped effects springs), and compiles the strict 8-category Self-Audit score.

For quick single-screen or prompt-only audits, run the review directly without spawning unnecessary subagents.

## Phase 3: Optional Live Runtime Verification (Web Dev Server / URL)

When auditing a live Web M3 application (or local dev server) and Chrome DevTools MCP (`chrome-devtools-mcp`) or the `browser` subagent is available, optionally verify runtime behavior that static analysis cannot observe:
- Inspect computed `--md-sys-color-*` / `--mat-sys-*` tokens in light mode, dark mode (`prefers-color-scheme: dark` / `[data-theme="dark"]`), and high contrast (`prefers-contrast: more`), checking live foreground/background pairs via `agy-m3 contrast`.
- Verify adaptive transitions across `Compact` (`375px`), `Medium` (`768px`), `Expanded` (`1024px`), and `Large` (`1440px`) viewports without horizontal overflow or stretched phone canvases.
- Verify visible `:focus-visible` rings, keyboard Tab/Escape navigation in modals/menus, and zero text clipping at `200%` text scaling.
- **Complementarity with `antigravity-ui`:** If the user also has `antigravity-ui` installed, pair this semantic M3 audit with `/ui live` for full multi-viewport computed-style & screenshot diagnostics.

## Anti-Pattern Audit Format

For every anti-pattern or violation found, report all four elements:

1. **Underlying problem** — name the exact semantic, structural, token, or accessibility defect (cite `file:line` or screen region).
2. **User or system consequence** — explain how it harms usability, comprehension, accessibility, dark/high-contrast mode, or maintainability.
3. **Semantic M3 alternative** — prescribe the exact M3 component, semantic role, or adaptive pattern (never just "change color/radius").
4. **Priority classification** — distinguish **Release Blocker** (required correction) from **Refinement** (optional improvement).

## Strict 8-Category Self-Audit Gate

Score every applicable category `0`, `1`, or `2` (`0` = incorrect/missing, `1` = partially correct/needs refinement, `2` = ready):

| Category | Score (`0`/`1`/`2`) | Concrete Evidence & Required Correction |
| :--- | :---: | :--- |
| Task clarity | | Primary user goal and action are obvious |
| Information hierarchy | | Grouping and emphasis are coherent |
| Component semantics | | Controls match their actual behavior |
| Token discipline | | Semantic roles are used consistently |
| Adaptive behavior | | Layout improves across relevant windows |
| States & feedback | | Important states and recovery are covered |
| Accessibility | | Targets, contrast, semantics, focus, scaling, reduced motion |
| Expressive restraint | | Expression improves hierarchy without creating noise |

### Approval Rules

- **Hard release gate:** Any `0` in **Component semantics**, **States & feedback**, or **Accessibility** (or any `BLOCKER` finding from `agy-m3 audit`) means **NOT READY FOR APPROVAL**.
- Never approve a UI merely because it "looks Material" (rounded cards, purple pills, Material Symbols, shadows).
- Never inflate scores to please the user; list concrete fixes to bring every category to `2`.
