---
name: m3-handoff
description: "Produce reproducible, implementation-ready Material Design 3 (M3) developer and Figma handoff specifications with semantic theme roles, exact component maps, full state matrices, accessibility requirements, spring motion specs, and up-to-date platform notes for Android/Jetpack Compose M3 1.5+, Compose Adaptive, Web (@material/web, Angular Material, semantic CSS tokens), and Wear OS."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 Developer & Figma Handoff (`m3-handoff`)

**Invocation:** `/m3-handoff` or `/m3 handoff`

## Reference Files

Load on demand from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- **Always load:** `../m3/references/accessibility.md`
- **Load as applicable:** `../m3/references/color-system.md`, `../m3/references/typography.md`, `../m3/references/shape-and-elevation.md`, `../m3/references/spacing-and-layout.md`, `../m3/references/component-selection.md`, `../m3/references/navigation.md`, `../m3/references/forms-and-input.md`, `../m3/references/feedback-and-overlays.md`, `../m3/references/adaptive-design.md`, `../m3/references/motion.md`, `../m3/references/m3-expressive.md`, `../m3/references/anti-patterns.md`, `../m3/references/wear-os.md`, `../m3/references/flutter-and-web.md`, `../m3/references/migration.md`

## 9-Section Handoff Contract

Provide enough precision for another designer or engineer to reproduce every decision without guesswork. Include all applicable sections:

1. **Design intent** — primary user goal, target platform, information hierarchy, M3 vs M3 Expressive choice, and any deliberate M3 departures (with rationale).
2. **Layout & adaptive behavior** — regions, panes (`list-detail`, `supporting pane`, `feed`), navigation transitions across window size classes (`Compact` through `Extra large`), readable width bounds, safe areas, insets, IME, and foldable hinge behavior.
3. **Theme roles** — semantic color pairings (`surface`, `onSurface`, `surfaceContainer*`, `primary`/`onPrimary`, `primaryFixed`/`onPrimaryFixed`, `inverseSurface`/`inverseOnSurface`/`inversePrimary`, `scrim`, `outlineVariant`, `errorContainer`/`onErrorContainer`), Baseline vs Emphasized typography roles, named corner/shape tokens, elevation usage, state-layer opacities, and light/dark + Standard/Medium/High contrast parity. Run `agy-m3 tokens` / `agy-m3 contrast` when emitting concrete token files.
4. **Component map** — exact M3 / M3 Expressive component type, size (`XS`–`XL` where applicable), and variant for every significant control (`Filled button`, `Split button`, `Connected button group`, `Switch`, `Filter chip`, `Floating toolbar`, `Loading indicator`, `Navigation rail`, `Outlined card`), plus immediate vs transactional behavior.
5. **States & feedback** — interaction (`default`, `hover 0.08`, `focus 0.10`, `pressed 0.10`, `dragged 0.16`, `selected`, `disabled`) and system states (`loading`/`busy`, `empty`, `error` with concrete data-preserving recovery, `success`).
6. **Accessibility** — target sizes (`48dp x 48dp` Android touch), deterministically verified contrast (`4.5:1` / `3:1`), accessible names for icon-only controls, screen-reader semantics, logical focus order, keyboard operation, 200% text scaling, localization/tall-script/RTL behavior, non-color state signals, and reduced-motion fallbacks.
7. **Motion** — `MotionScheme.standard()` vs `MotionScheme.expressive()`, Spatial vs critically damped (`damping = 1.0`) Effects springs, shape-morphing transitions, CSS curve equivalents for Web, and reduced-motion behavior.
8. **Implementation notes** — platform caveats, library maintenance realities, stable vs experimental APIs, and clearly marked custom components inheriting system token/state/a11y logic.
9. **Self-audit** — 8-category score table (`0`/`1`/`2`) whenever delivering a review or production-readiness spec.

## Semantic Role Notation Standard

Prefer semantic specifications:

```text
Screen background: surface
Primary text: onSurface
Secondary text: onSurfaceVariant
Primary CTA: filled button / primary + onPrimary
Theme-invariant accent badge: primaryFixed + onPrimaryFixed
Secondary CTA: outlined button / outline + primary
Section container: surfaceContainer
Subtle separator: outlineVariant
Snackbar: inverseSurface + inverseOnSurface (action: inversePrimary)
Modal backdrop: scrim
Error region: errorContainer + onErrorContainer
```

## Platform Implementation Guidance

### Android / Jetpack Compose

- Use `androidx.compose.material3` (**Compose Material 3 1.5.0+** graduated core M3 Expressive APIs — `SplitButton`, `ButtonGroup`, `FloatingToolbar`, wavy progress indicators, nested menus, segmented list items, `MotionScheme.expressive()`, and global brand font theming — to **stable**).
- **Never introduce Compose Material 2 (`androidx.compose.material.*`)**: it is officially deprecated and unmaintained (note: `androidx.compose.material.icons` remains valid for Material icons).
- Use **Material 3 Adaptive** (`androidx.compose.material3.adaptive`: `currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`, `SupportingPaneScaffold`) with native `Large` and `Extra large` width support.
- Bind screens strictly to `MaterialTheme.colorScheme`, `MaterialTheme.typography`, `MaterialTheme.shapes`, and `MaterialTheme.motionScheme`.
- Treat edge-to-edge rendering and `WindowInsets` as first-class layout concerns.
- For **Wear OS**, use **Wear Material 3** (`androidx.wear.compose.material3`, `TransformingLazyColumn`, `EdgeButton`, dark OLED surfaces — see `../m3/references/wear-os.md`) — never mix mobile M3 components onto Wear OS.
- Verify current `developer.android.com` release notes before hardcoding exact Gradle artifact versions or newer opt-in APIs.

### Flutter, Angular & Web Platforms

Load `../m3/references/flutter-and-web.md` when handing off to Flutter, Angular Material, or Web:

- **Flutter**: First-class Material 3 (`ThemeData(useMaterial3: true)`, `ColorScheme.fromSeed` + `DynamicSchemeVariant`, tonal `surfaceContainer*` hierarchy; scaffoldable via `agy-m3 tokens --format flutter`). Never opt out via `useMaterial3: false` or use legacy `RaisedButton`/`FlatButton`.
- **Library status awareness on Web:**
  - **`material-components-web` (MDC-Web)** is archived/legacy — never recommend it for new projects.
  - **`@material/web`** is maintained by Google in **minimum maintenance mode** (incremental updates such as v2.5.0 `labs` utilities and Tailwind styling helpers, lagging behind Compose/Flutter on M3 Expressive components). State this tradeoff transparently rather than promising full M3 Expressive parity out of the box.
  - For **Angular**, prefer **Angular Material** (`@angular/material`), Google's actively maintained framework-native M3 library (`mat.theme(...)` / `--mat-sys-*`; scaffoldable via `agy-m3 tokens --format angular`).
  - For **React / Vue / Svelte / Tailwind / vanilla Web**, implement clean semantic M3 CSS custom properties (`--md-sys-color-*`, `--md-sys-typescale-*`, `--md-sys-shape-corner-*`, `--md-sys-state-*-opacity` — scaffoldable via `agy-m3 tokens --format css` or `--format tailwind`) over native semantic HTML + ARIA rather than forcing Android-specific quirks, and export W3C DTCG tokens (`--format dtcg`) for Figma / Style Dictionary sync.
- Reproduce M3 semantics, token relationships, state layers, and hierarchy while preserving native Web keyboard/ARIA accessibility, and mark custom M3 Expressive components (such as Floating Toolbars, Split Buttons, or spring CSS curves) clearly.

When asked to write code rather than a spec, implement these exact handoff decisions directly in the project's codebase.
