# Material 2 to Material 3 & Expressive Migration

Use this reference when migrating existing Jetpack Compose, Wear OS, Angular Material, Web (MDC-Web), or Flutter codebases to Material Design 3 and optional M3 Expressive.

## Core migration principle

Migrate **semantics and token layers first**, then upgrade components screen by screen. Never run a visual reskin (swapping colors or radii) while leaving deprecated Material 2 runtime primitives, elevation overlays, or legacy state models underneath.

## Phase 1: Baseline inventory

Run the deterministic auditor before changing code to map every deprecated dependency, import, and accessibility blocker:

```bash
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" audit . --format md
```

Triage findings in order:
1. **Dependencies & imports** (`M3-DEP-*`, `M3-COMPOSE-M2-IMPORT`, `M3-WEAR-M2-IMPORT`, `M3-WEB-MDC-LEGACY`, `M3-ANGULAR-LEGACY-M2`, `M3-FLUTTER-M2-OPT-OUT`)
2. **Theme & color tokens** (`M3-WEB-TOKEN-CONTRAST`, `M3-COMPOSE-RAW-COLOR`, missing dark/high-contrast parity)
3. **Component semantics & accessibility** (`M3-COMPOSE-ICON-A11Y`, `M3-COMPOSE-SMALL-TOUCH-TARGET`, `M3-WEB-ICON-A11Y`, `M3-COMPOSE-EXTENDED-FAB-PAIRING`)
4. **Expressive upgrades** (`M3-COMPOSE-LEGACY-SEGMENTED`, `MotionScheme`, Connected Button Groups, `LoadingIndicator`)

## Android / Jetpack Compose (M2 -> M3 1.5+)

### Dependencies
- Replace `androidx.compose.material:material` with `androidx.compose.material3:material3` (`1.5.0+` for stable M3 Expressive APIs).
- Keep `androidx.compose.material:material-icons-core` / `material-icons-extended` (icons remain shared and valid).
- Add `androidx.compose.material3.adaptive:*` for `currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`, and `SupportingPaneScaffold`.

### Theme & surface hierarchy
| Material 2 (`androidx.compose.material`) | Material 3 (`androidx.compose.material3`) |
| :--- | :--- |
| `MaterialTheme.colors` (`primaryVariant`, `isLight`) | `MaterialTheme.colorScheme` (44 semantic roles incl. `surfaceContainer*`, `Fixed`, `inverse*`) |
| Dark-mode `LocalElevationOverlay` tinting | Tonal `surfaceContainerLowest` -> `surfaceContainerHighest` role hierarchy |
| `MaterialTheme.typography` (`h1`..`h6`, `subtitle1`, `caption`) | 30-style semantic scale (`display*`, `headline*`, `title*`, `body*`, `label*` — Baseline + Emphasized) |
| `MaterialTheme.shapes` (`small`, `medium`, `large`) | Named corner scale (`extraSmall`, `small`, `medium`, `large`, `extraLarge`) + `MaterialShapes` |
| Ad-hoc `tween()` / `spring()` durations | `MaterialTheme.motionScheme` (`MotionScheme.standard()` / `MotionScheme.expressive()`) |

### Component mapping
| Legacy M2 / Early M3 | Target M3 / M3 Expressive (Compose 1.5+) |
| :--- | :--- |
| `ScaffoldState` + `rememberScaffoldState()` | `SnackbarHostState` + `DrawerState` (decoupled state holders) |
| `BottomNavigation` / `BottomNavigationItem` | `NavigationBar` / `NavigationBarItem` (or `NavigationSuiteScaffold` for adaptive nav) |
| `TopAppBar` (fixed elevation) | `TopAppBar`, `CenterAlignedTopAppBar`, `MediumTopAppBar`, `LargeTopAppBar` with scroll behavior |
| `ModalBottomSheetLayout` | `ModalBottomSheet` |
| `Button` / `OutlinedButton` / `TextButton` | Add `FilledTonalButton`, `ElevatedButton`, `SplitButton` (`XS`–`XL`) |
| `SingleChoiceSegmentedButtonRow` / `MultiChoiceSegmentedButtonRow` | Connected `ButtonGroup` with shape-morphing toggle buttons (in M3 Expressive) |
| Indeterminate `CircularProgressIndicator` (`< 5s` waits) | `LoadingIndicator` (M3 Expressive shape-morphing wait indicator) |
| Manual `WindowMetricsCalculator` | `currentWindowAdaptiveInfo()` + `ListDetailPaneScaffold` / `SupportingPaneScaffold` |

### Coexistence rules during incremental Compose migration
- Never import both `androidx.compose.material.Text` and `androidx.compose.material3.Text` inside the same composable file; convert whole screens/modules atomically.
- Explicitly set `background`, `onBackground`, `surfaceVariant`, and `surfaceTint` in `lightColorScheme()` / `darkColorScheme()` so unmigrated components never fall back to Material's default purple baseline.

## Wear OS (Wear M2 -> Wear M3)

- Replace `androidx.wear.compose:compose-material` with `androidx.wear.compose:compose-material3`.
- Migrate `ScalingLazyColumn` to `TransformingLazyColumn` where supported, bottom primary actions to `EdgeButton`, and legacy chip/toggle-chip rows to Wear M3 `Button` / `SwitchButton` / `CheckboxButton` / `RadioButton` (see `wear-os.md`).

## Web & Angular Material

### Archived `material-components-web` (`@material/mdc-*`)
- Remove `material-components-web` and `@material/mdc-*` packages from `package.json`, CSS/SCSS `@use`/`@import`, and JS/TS imports.
- For **Angular**: migrate directly to `@angular/material` M3 (`mat.theme(...)` and `--mat-sys-*`).
- For **React / Vue / Svelte / vanilla Web**: scaffold semantic M3 CSS tokens via `agy-m3 tokens --format css` (or `--format tailwind`) over native semantic HTML + ARIA.

### Angular Material M2 (`mat-legacy-*`) -> M3
- Remove `@angular/material/legacy-*` imports and `.mat-legacy-*` CSS overrides.
- Replace `mat.define-light-theme` / `mat.define-dark-theme` / `mat.legacy-core` with `mat.theme((color: ..., typography: ..., density: ...))` and `--mat-sys-*` system variables.

## Flutter (Material 2 -> Material 3)

- Remove `useMaterial3: false` from `ThemeData`.
- Replace `primarySwatch` / `accentColor` with `ColorScheme.fromSeed(...)` or contrast-verified `ColorScheme` generated via `agy-m3 tokens --format flutter`.
- Replace `RaisedButton`, `FlatButton`, and `OutlineButton` with `ElevatedButton` / `FilledButton`, `TextButton`, and `OutlinedButton`.

## Migration sign-off checklist

- Zero `M3-DEP-*`, `M3-COMPOSE-M2-IMPORT`, `M3-WEAR-M2-IMPORT`, `M3-WEB-MDC-LEGACY`, `M3-ANGULAR-LEGACY-M2`, or `M3-FLUTTER-M2-OPT-OUT` findings remain.
- Light, dark, Medium, and High contrast schemes are verified via `agy-m3 contrast` / `agy-m3 audit`.
- Screen-reader semantics, 48dp touch targets, 200% text scaling, and reduced-motion fallbacks pass `accessibility.md`.
