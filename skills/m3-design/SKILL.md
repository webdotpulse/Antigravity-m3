---
name: m3-design
description: "Design or redesign Material Design 3 (M3) screens, app flows, component hierarchies, interactive states, forms, overlays, spring motion, and optional Material 3 Expressive moments. Use when creating new M3 UIs, choosing M3 components (buttons XS-XL, Split button, Connected button groups, FAB menu, Floating toolbar, Loading indicator, cards, chips, lists, switches, dialogs, sheets, snackbars), or applying M3 Expressive with restraint."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 Screen & Component Design (`m3-design`)

**Invocation:** `/m3-design` or `/m3 design`

## Reference Files

Load only the references needed for the screen being designed from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- `../m3/references/component-selection.md` — actions (`XS`–`XL` buttons, Split button, Connected button groups, FAB menu, Floating toolbar), selection/toggles, chips, lists vs cards, inputs, feedback & overlays
- `../m3/references/forms-and-input.md` — field choice, persistent labels, validation, immediate vs transactional settings, IME/keyboard
- `../m3/references/feedback-and-overlays.md` — `inverseSurface` snackbars, dialogs, bottom sheets, `LoadingIndicator` (`< 5s`) vs determinate/wavy progress, empty & error recovery states
- `../m3/references/motion.md` — physics-based spring motion (`MotionScheme.standard()` vs `MotionScheme.expressive()`), spatial vs critically damped effects springs & reduced-motion guarantees
- `../m3/references/m3-expressive.md` — optional expressive levers (color, 35-shape library, size, springs, containment, 15 Emphasized type styles) & 5-question restraint test
- `../m3/references/accessibility.md` — mandatory release gate before finalizing any design
- `../m3/references/anti-patterns.md` — pre-delivery check against fake-Material and deprecated M2 shortcuts

For theme tokens, multi-breakpoint architecture, or Wear OS / Flutter / Web platform nuances, pair with `m3-tokens` and `m3-adaptive` (or load `color-system.md`, `typography.md`, `shape-and-elevation.md`, `adaptive-design.md`, `navigation.md`, `spacing-and-layout.md`, `../m3/references/wear-os.md`, `../m3/references/flutter-and-web.md`).

## Workflow

1. **Clarify Product & Task Context**
   - Identify platform (Android/Jetpack Compose M3 1.5+, Web, Wear OS, cross-platform), primary user goal, primary CTA, top-level destinations, data density, input modes (touch, pointer, keyboard), required edge states, window widths, and whether M3 Expressive is desired.
   - State conservative M3-aligned assumptions explicitly when non-blocking details are missing.
2. **Establish Information Architecture Before Styling**
   - Group related content by user task, separate navigation from contextual actions, isolate destructive actions from routine actions, eliminate duplicate controls, and use progressive disclosure for secondary/advanced options.
3. **Select Components by Purpose and Behavior**
   - Read `../m3/references/component-selection.md` and run the 6-question component decision test for every key control:
     1. Is it navigation, action, selection, input, content, or feedback?
     2. Is the state change immediate (e.g. independent `Switch`) or transactional (explicit Save/Apply)?
     3. What is its emphasis relative to nearby controls (avoid multiple competing filled primary buttons or competing FABs)?
     4. Does an established M3 / M3 Expressive control already solve it (e.g., **Connected button group** over legacy segmented button, **Split button** for default + variants, **FAB menu** from a standard FAB for 2–6 related actions, **Floating toolbar** for floating contextual actions)?
     5. What are all its interaction and system states?
     6. Can it be operated and understood accessibly?
   - Prefer lists / segmented list items and spacing over carding every row; reserve chips strictly for assist, filter, input, or suggestion roles.
4. **Design Forms, Settings & Feedback Flows**
   - Read `../m3/references/forms-and-input.md` and `../m3/references/feedback-and-overlays.md` when designing data entry, settings, validation, or overlays.
   - Use **Loading Indicator** for short waits (`< 5s`) and pull-to-refresh; determinate (or expressive wavy) progress for measurable tasks; `inverseSurface` / `inverseOnSurface` / `inversePrimary` for non-blocking snackbars; and `scrim` for modal dialogs/sheets.
5. **Define Complete State Coverage**
   - Specify every relevant state including M3 state-layer opacities (`hover 0.08`, `focus 0.10`, `pressed 0.10`, `dragged 0.16`, `disabled 0.38`/`0.12`), `selected` (including optional shape morphing), `loading`/`busy`, `empty`, `error` (with data-preserving recovery), and `success`.
   - Never communicate state using color alone.
6. **Apply Optional Spring Motion & M3 Expressive With Restraint**
   - Load `../m3/references/motion.md` when motion applies: separate bouncy Spatial springs from critically damped (`damping = 1.0`) Effects springs, and guarantee reduced-motion clarity.
   - Load `../m3/references/m3-expressive.md` only when requested or clearly appropriate; concentrate expression in 1–2 focal moments while keeping routine forms, settings, reading, and dense productivity surfaces calm.
7. **Run Accessibility & Anti-Pattern Release Gate**
   - Always load `../m3/references/accessibility.md` and `../m3/references/anti-patterns.md` before finishing, and verify custom color pairs via `"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" contrast --fg <fg> --bg <bg>`.
   - For complex screens, optionally delegate accessibility review to `m3-a11y` and architecture review to `m3-architect`.
   - When implementing code, apply every design decision directly using semantic theme tokens rather than stopping at prose.
