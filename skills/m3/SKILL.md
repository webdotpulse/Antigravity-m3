---
name: m3
description: "Material Design 3 (M3), Material You, and Material 3 Expressive UI/UX orchestrator hub for Google Antigravity. Use to design, redesign, audit, migrate, theme, adapt, or hand off interfaces where Material Design 3 is required. Routes to 6 focused sub-skills (m3-design, m3-audit, m3-tokens, m3-adaptive, m3-handoff, m3-migrate), 4 specialist sub-agents, 16 progressive-disclosure references, and the zero-dependency agy-m3 CLI. Triggers on: Material Design 3, M3, Material You, M3 Expressive, Jetpack Compose Material 3, Wear Material 3, Flutter Material 3, M3 tokens, M3 audit, M3 migrate, /m3."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Antigravity M3 (`m3`): Orchestrator Hub & Decision Engine

**Invocation:** `/m3 $ARGUMENTS`, where the first token selects the focused workflow (`design`, `audit`, `tokens`, `adaptive`, `handoff`, `migrate`, `preview`, `doctor`) or runs the full Material Design 3 decision engine directly.

**Deterministic CLI (zero external dependencies):**

- POSIX: `"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" <doctor|contrast|tokens|preview|audit>` (substitute `./scripts/agy-m3` inside a local checkout)
- Native Windows: `"%USERPROFILE%\.gemini\config\plugins\antigravity-m3\scripts\agy-m3.cmd" <doctor|contrast|tokens|preview|audit>`

## Quick Command Reference

| Command | Sub-Skill / Tool | Purpose |
| :--- | :--- | :--- |
| `/m3 design` | `m3-design` | End-to-end screen/flow design, semantic component selection, states, spring motion & optional M3 Expressive |
| `/m3 audit` | `m3-audit` + `agy-m3 audit` | Static Compose/Wear/Web/Angular/Flutter linting (`text`/`json`/`sarif`/`md`) + parallel multi-agent review & 8-category Self-Audit |
| `/m3 tokens` | `m3-tokens` + `agy-m3 tokens` / `contrast` / `preview` | 44-role colors (6 dynamic variants, 3 contrast tiers), 30-style typography, shape, springs, 7 export formats & offline HTML preview |
| `/m3 adaptive` | `m3-adaptive` | Window size classes (`Compact` through `Extra large`), canonical layouts, `NavigationSuiteScaffold` / adaptive nav & insets |
| `/m3 handoff` | `m3-handoff` | Reproducible 9-section developer & Figma handoff specs (Compose M3 1.5+, Adaptive, Wear OS, Flutter, Angular, Web) |
| `/m3 migrate` | `m3-migrate` + `agy-m3 audit` | Staged Material 2 -> Material 3 & M3 Expressive migration across Compose, Wear OS, MDC-Web, Angular, and Flutter |
| `/m3 doctor` | `agy-m3 doctor` | Verify Python runtime, plugin manifest, skills, subagents, references, and rules budget |

## Purpose

Create interfaces that **behave like Material Design 3**, not interfaces that merely look rounded or "Google-like."

Treat M3 as a system:

**user goal -> information architecture -> hierarchy -> adaptive layout -> semantic tokens -> components -> states -> interaction -> spring motion -> accessibility -> visual expression**

M3 Expressive is optional. Use it to strengthen hierarchy, usability, recognition, and emotional clarity; never use it as permission to make every element loud.

## Source of truth

1. Prefer current official Material 3 guidance at `https://m3.material.io/`.
2. For Android implementation details, prefer `https://developer.android.com/`.
3. Treat design guidance separately from implementation-library/API status.
4. Verify current official guidance before asserting exact dimensions, dependency versions, experimental API names, or recently changed behavior.
5. Never silently mix deprecated Material 2 (`androidx.compose.material` or archived `material-components-web`) rules into Material 3.
6. Pixel and Google-app screenshots are examples, not the specification.

## Core rules

### MUST

- Start from the user's task, content, hierarchy, and platform before styling.
- Use semantic design tokens instead of scattered one-off values (including `surfaceContainer*`, `Fixed`, `inverse*`, `scrim`, state-layer opacities, and contrast tiers).
- Choose components by purpose and behavior, not visual resemblance.
- Prefer established M3/platform components when they solve the interaction.
- Define important states: default, pressed, focus, hover where applicable, dragged, selected, disabled, loading, error, empty, and success where relevant.
- Design for the available window rather than a guessed device category.
- Preserve accessible contrast (verified deterministically via `agy-m3 contrast`), target size, focus, semantics, scaling, and non-color state communication.
- Respect system bars, safe areas, cutouts, keyboards/IME, foldable hinges, and edge-to-edge behavior where applicable.
- Keep primary actions distinguishable from secondary and destructive actions.
- Make custom components inherit the token, state-layer, motion, and accessibility logic of the system.
- Explain deliberate departures from M3 when product requirements justify them.

### MUST NOT

- Do not "Materialize" a screen by only adding large radii, pastel colors, shadows, or Material Symbols.
- Do not hardcode raw colors throughout screens when semantic roles can be used.
- Do not use color alone to communicate meaning or state.
- Do not wrap every section or list row in a card.
- Do not maximize corner radius on every component.
- Do not use FABs for minor, destructive, or ambiguous actions, and never expand a FAB menu from an Extended FAB.
- Do not use chips as generic buttons or primary navigation.
- Do not use tabs for unrelated top-level destinations.
- Do not make all components equally expressive or let opacity/color effects springs overshoot.
- Do not invent a new control when an established M3/platform control already solves the interaction.
- Do not sacrifice accessibility to preserve a visual composition.
- Do not stretch a compact/mobile layout unchanged across wide windows.

## Progressive-disclosure references

All 16 reference guides live in `references/` beside this `SKILL.md` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`). Load only the references needed for the current task. Do not read every reference by default.

| Need | Read |
| :--- | :--- |
| Color roles, Fixed/Inverse, contrast tiers, state layers, dark/dynamic color | `references/color-system.md` |
| 30-style type scale (Baseline + Emphasized), scaling, script height | `references/typography.md` |
| Corner scale, 35-shape library, shape morphing, cards, tonal elevation | `references/shape-and-elevation.md` |
| Spacing, alignment, readable widths, safe areas | `references/spacing-and-layout.md` |
| Buttons (`XS`–`XL`), Split button, Button groups, FAB menu, Floating toolbar, chips, inputs | `references/component-selection.md` |
| Navigation bar/rail/drawer, `NavigationSuiteScaffold`, tabs, app bars | `references/navigation.md` |
| Forms, validation, settings, text input | `references/forms-and-input.md` |
| Snackbar, dialog, sheet, Loading indicator, wavy progress, empty/error states | `references/feedback-and-overlays.md` |
| Responsive, tablet, foldable, desktop, `ListDetailPaneScaffold`, multi-pane | `references/adaptive-design.md` |
| Accessibility audit or any final UI review | `references/accessibility.md` |
| Spring physics (`MotionScheme`), spatial vs effects springs, shape morphing | `references/motion.md` |
| Material 3 Expressive levers, components & restraint test | `references/m3-expressive.md` |
| Final audit / suspicious "Material-looking" UI / legacy M2 checks | `references/anti-patterns.md` |
| Migrating legacy Compose M2, Wear M2, MDC-Web, Angular M2, or Flutter M2 | `references/migration.md` |
| Smartwatch / Wear OS Material 3 (`TransformingLazyColumn`, `EdgeButton`, OLED) | `references/wear-os.md` |
| Flutter M3, Angular Material M3, `@material/web`, Semantic Web CSS & Tailwind v4 | `references/flutter-and-web.md` |

For a broad end-to-end design, load references incrementally as decisions require them. Always include `references/accessibility.md` before final approval.

## Workflow

Follow this order unless the task explicitly scopes one stage (or delegate to the matching `m3-*` sub-skill):

1. **Understand the product** — identify platform, primary user goal/action, top-level destinations, content hierarchy, data density, input methods, brand constraints, required states/edge cases, target window sizes, and whether M3 Expressive is appropriate.
2. **Establish information architecture** — group related content, separate navigation from actions, isolate destructive actions, remove duplicates, and define progressive disclosure before styling.
3. **Choose adaptive structure** — read `references/adaptive-design.md` and `references/navigation.md` (or invoke `m3-adaptive`). Prefer canonical patterns (`list-detail`, `supporting pane`, `feed`, adaptive navigation).
4. **Build the theme semantically** — read color, typography, shape/elevation, and spacing references (or invoke `m3-tokens` + `agy-m3 tokens`). Enforce `reference/system tokens -> semantic/system roles -> component tokens`.
5. **Select components** — read `references/component-selection.md` plus `references/forms-and-input.md` and `references/feedback-and-overlays.md` as needed (or invoke `m3-design`).
6. **Define states and feedback** — cover default, hover (`0.08`), focus (`0.10`), pressed (`0.10`), dragged (`0.16`), selected, disabled, loading (`LoadingIndicator` for `< 5s` vs determinate/indeterminate progress), empty, error (with recovery), and success.
7. **Apply accessibility** — read `references/accessibility.md` and verify contrast via `agy-m3 contrast`. Accessibility is a release requirement; never defer it to visual polish.
8. **Add spring motion** — read `references/motion.md` only when motion applies (`MotionScheme.standard()` vs `MotionScheme.expressive()`, spatial vs critically damped effects springs).
9. **Apply M3 Expressive if appropriate** — read `references/m3-expressive.md`. Concentrate expression in 1–2 focal moments; keep routine forms, settings, reading, and dense productivity surfaces calm.
10. **Audit before approval** — run `agy-m3 audit` on codebases, read `references/anti-patterns.md` (or invoke `m3-audit`), and score the Self-audit below.

## Parallel Multi-Agent Orchestration

For large multi-screen designs or full codebase/spec M3 audits, fan out in parallel using Google Antigravity's `run_workflow` (`parallel(...)` + `agent(..., type_name="m3-*")`) or `invoke_subagent`:

- `m3-architect` — IA, adaptive window size classes, canonical layouts, navigation & component semantics
- `m3-tokens` — semantic color/surface/fixed/inverse roles, 30-style type, shape, elevation & deterministic contrast
- `m3-a11y` — touch targets, deterministic contrast, semantics, focus/keyboard, scaling, localization & reduced motion
- `m3-auditor` — static `agy-m3 audit`, anti-pattern detection, expressive restraint & strict 8-category Self-Audit

## Self-audit

Before delivering a design or completing a review, score each applicable category `0`, `1`, or `2` (`0` = incorrect/missing, `1` = partially correct/needs refinement, `2` = ready):

| Category | Check |
| :--- | :--- |
| Task clarity | Primary user goal and action are obvious |
| Information hierarchy | Grouping and emphasis are coherent |
| Component semantics | Controls match their actual behavior |
| Token discipline | Semantic roles are used consistently |
| Adaptive behavior | Layout improves across relevant windows |
| States & feedback | Important states and recovery are covered |
| Accessibility | Targets, contrast, semantics, focus, scaling, reduced motion |
| Expressive restraint | Expression improves hierarchy without creating noise |

A design with any `0` in **component semantics**, **states & feedback**, or **accessibility** is not ready for approval. Never inflate scores; state the concrete issue and correction.

## Sub-Skills

1. **m3-design**: End-to-end M3 screen/flow design, semantic component selection, states, spring motion & optional M3 Expressive
2. **m3-audit**: Deterministic `agy-m3 audit` (`text`/`json`/`sarif`/`md`) + parallel multi-agent review, optional live verification & 8-category Self-Audit
3. **m3-tokens**: 44-role colors (6 dynamic variants, 3 contrast tiers), 30-style typography, shape, elevation, 7 export formats & `agy-m3 preview`
4. **m3-adaptive**: Window size classes (`Compact` to `Extra large`), canonical multi-pane scaffolds, adaptive navigation & insets
5. **m3-handoff**: Reproducible 9-section developer & Figma handoff (Compose M3 1.5+, Adaptive, Wear OS, Flutter, Angular, Web)
6. **m3-migrate**: Staged Material 2 -> Material 3 & M3 Expressive migration across Compose, Wear OS, MDC-Web, Angular, and Flutter

## Subagents

- `m3-architect`
- `m3-tokens`
- `m3-a11y`
- `m3-auditor`

## Final principle

**Material Design 3 is a semantic, adaptive, accessible design system.**

A successful M3 interface remains coherent when brand colors change, the window resizes, dark or high-contrast theme turns on, text scales up, keyboard replaces touch, or expressive styling is reduced. If a design only works because every surface is rounded and colorful, it is not a robust Material 3 design.
