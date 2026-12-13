# Flutter, Angular Material & Web Platform Guidance

Use this reference when translating Material Design 3 semantics, tokens, and optional M3 Expressive patterns onto **Flutter**, **Angular Material**, **`@material/web`**, or **React / Vue / Svelte / Tailwind / Vanilla Web**.

## Platform reality check

Separate **Material 3 design guidance** (universal) from **toolkit API coverage** (platform-specific):

| Platform / Toolkit | Status & Recommendation | Token Scaffolding via `agy-m3` |
| :--- | :--- | :--- |
| **Jetpack Compose (`androidx.compose.material3` 1.5+)** | Primary first-class M3 & M3 Expressive reference runtime (stable `SplitButton`, `ButtonGroup`, `FloatingToolbar`, `MotionScheme`, Compose Adaptive). | `agy-m3 tokens --format compose` |
| **Flutter (`package:flutter/material.dart`)** | First-class, actively maintained Material 3 (`useMaterial3: true` default, `ColorScheme.fromSeed`, `DynamicSchemeVariant`). | `agy-m3 tokens --format flutter` |
| **Angular (`@angular/material`)** | Actively maintained Google framework-native M3 library (`mat.theme(...)`, `--mat-sys-*` system variables). Prefer over `@material/web` in Angular apps. | `agy-m3 tokens --format angular` |
| **React / Vue / Svelte / Vanilla Web** | Build semantic `--md-sys-*` CSS custom properties over native semantic HTML + ARIA (or Tailwind v4 `@theme` bound to `--md-sys-*`). | `agy-m3 tokens --format css` / `tailwind` |
| **`@material/web`** | Maintained by Google in **minimum maintenance mode** (lagging Compose/Flutter on M3 Expressive components). Disclose this transparently; do not promise out-of-the-box Expressive parity. | `agy-m3 tokens --format css` |
| **Figma / Style Dictionary / Multi-platform pipelines** | Export W3C Design Tokens Community Group (DTCG) `.tokens.json` for cross-tool synchronization. | `agy-m3 tokens --format dtcg` |
| **`material-components-web` (`@material/mdc-*`)** | **Archived / legacy.** Never use in new projects; migrate off immediately. | See `migration.md` |

## Flutter Material 3

- Always ensure `ThemeData(useMaterial3: true)` (never opt out with `useMaterial3: false`).
- Prefer `ColorScheme.fromSeed(seedColor: ..., brightness: ..., dynamicSchemeVariant: DynamicSchemeVariant.tonalSpot | expressive | vibrant | neutral | monochrome | fidelity)` or explicit contrast-verified `ColorScheme` definitions (including `light`, `dark`, and `highContrastTheme` / `highContrastDarkTheme`).
- Use tonal surface roles (`surfaceContainerLowest`..`surfaceContainerHighest`) rather than legacy `background` or heavy shadow elevations.
- Use M3 widgets: `FilledButton`, `FilledButton.tonal`, `ElevatedButton`, `OutlinedButton`, `TextButton`, `NavigationBar`, `NavigationRail`, `NavigationDrawer`, `SegmentedButton`, `SearchAnchor`, `Badge`. Never use removed/deprecated M2 widgets (`RaisedButton`, `FlatButton`, `OutlineButton`).
- Respect `MediaQuery.textScalerOf(context)` (200% text scaling), `MediaQuery.disableAnimationsOf(context)` (reduced motion), and `Semantics` labels on icon-only controls.

## Angular Material M3

- Use `@use '@angular/material' as mat;` with `mat.theme((color: ..., typography: ..., density: 0))` and `--mat-sys-*` system variables instead of legacy M2 `mat.define-light-theme` / `mat.legacy-core` / `mat-legacy-*`.
- Pair `color-scheme: light dark` with explicit dark/high-contrast overrides so user theme toggles never fight OS preferences.
- Always provide `aria-label` or `[attr.aria-label]` on `<button mat-icon-button>` and `<button mat-fab>`.

## Semantic Web CSS & Tailwind CSS v4

- Keep all color, typography, corner, state-layer, and motion tokens in a semantic `--md-sys-*` layer (`:root`, `[data-theme="light"]`, `[data-theme="dark"]`, `@media (prefers-color-scheme: dark)`, `@media (prefers-contrast: more)`, and `@media (prefers-color-scheme: dark) and (prefers-contrast: more)`).
- When using **Tailwind CSS v4**, bind `@theme inline { --color-primary: var(--md-sys-color-primary); ... }` so Tailwind utility classes (`bg-surface-container`, `text-on-surface`, `rounded-md-medium`) automatically inherit Light/Dark and High-Contrast updates without duplicating hex values.
- Implement M3 state layers cleanly via `color-mix(in srgb, currentColor calc(var(--md-sys-state-hover-opacity) * 100%), transparent)` or pseudo-element overlays (`::before`) using `0.08` hover, `0.10` focus/pressed, `0.16` dragged.
- Map M3 Expressive **Spatial springs** to CSS `linear()` spring approximations (or snappy overshooting `cubic-bezier`) and **Effects springs** (opacity, color) strictly to non-overshooting `cubic-bezier` curves, always gated by `@media (prefers-reduced-motion: reduce)`.
- Preserve native Web ergonomics: semantic `<button>`, `<nav>`, `<dialog>`, `aria-pressed`, roving `tabindex` in connected button groups/tabs, `:focus-visible` outlines (never bare `outline: none`), and zoom-friendly `<meta name="viewport">` (never `user-scalable=no`).
