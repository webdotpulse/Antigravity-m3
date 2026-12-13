---
name: m3-migrate
description: "Migrate legacy Material Design 2 (Compose Material 2, Wear Compose Material 2, archived material-components-web / MDC-Web, Angular Material M2 mat-legacy-*, Flutter useMaterial3: false) and early M3 codebases cleanly to Material Design 3 (2026 specs) and optional M3 Expressive. Combines agy-m3 audit inventory, semantic token scaffolding, incremental screen migration, and regression verification."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 Migration Workflow (`m3-migrate`)

**Invocation:** `/m3-migrate` or `/m3 migrate`

## Reference Files

Load from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- **Always load:** `../m3/references/migration.md`, `../m3/references/anti-patterns.md`, `../m3/references/accessibility.md`
- **Load as needed by platform:** `../m3/references/color-system.md`, `../m3/references/component-selection.md`, `../m3/references/adaptive-design.md`, `../m3/references/motion.md`, `../m3/references/wear-os.md`, `../m3/references/flutter-and-web.md`

## Workflow

1. **Phase 1: Deterministic Migration Inventory**
   - Run `agy-m3 audit` first to pinpoint every legacy dependency, import, contrast failure, and M2 widget (substitute `./scripts/agy-m3` inside a local checkout; `scripts\agy-m3.cmd` on native Windows):
     ```bash
     "$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" audit . --format md
     ```
   - Classify blockers by layer: **Build manifests** (`M3-DEP-*`), **M2 imports & legacy widgets** (`M3-COMPOSE-M2-IMPORT`, `M3-WEAR-M2-IMPORT`, `M3-WEB-MDC-LEGACY`, `M3-ANGULAR-LEGACY-M2`, `M3-FLUTTER-M2-*`), **Tokens & contrast** (`M3-WEB-TOKEN-CONTRAST`, `M3-COMPOSE-RAW-COLOR`), and **Expressive upgrades** (`M3-COMPOSE-LEGACY-SEGMENTED`).
2. **Phase 2: Establish the Semantic Token Layer First**
   - Generate contrast-verified 44-role semantic tokens from the project's brand seed via `agy-m3 tokens --seed "<hex>" --format <compose|css|tailwind|angular|flutter|dtcg> --variant <tonal-spot|expressive|vibrant|neutral|monochrome|fidelity>`.
   - On Jetpack Compose, explicitly populate `background`, `onBackground`, `surfaceVariant`, and `surfaceTint` alongside `surfaceContainer*` and `Fixed` roles so unmigrated components never fall back to default Material purple.
   - Verify Light, Dark, Medium, and High contrast parity before migrating individual screens (optionally inspect with `agy-m3 preview --seed "<hex>" --out m3-preview.html`).
3. **Phase 3: Migrate Screen by Screen (No Mixed M2/M3 Semantics)**
   - Convert one module or screen completely rather than mixing `androidx.compose.material.*` and `androidx.compose.material3.*` in the same file.
   - Replace elevation overlays with tonal `surfaceContainer*` hierarchy; migrate `BottomNavigation` -> `NavigationBar` / `NavigationSuiteScaffold`, `ScaffoldState` -> `SnackbarHostState`, `WindowMetricsCalculator` -> `currentWindowAdaptiveInfo()`, legacy segmented buttons -> Connected `ButtonGroup`, and short `< 5s` indeterminate spinners -> `LoadingIndicator`.
   - On Web, replace archived `material-components-web` / `@material/mdc-*` and legacy Angular `mat-legacy-*` / `mat.define-light-theme` with Angular Material M3 (`mat.theme(...)`) or semantic `--md-sys-*` CSS tokens over native HTML + ARIA.
   - On Wear OS, migrate `androidx.wear.compose.material` strictly to `androidx.wear.compose.material3` (`TransformingLazyColumn`, `EdgeButton`, dark OLED surfaces).
   - On Flutter, remove `useMaterial3: false`, adopt `ColorScheme.fromSeed` / `DynamicSchemeVariant`, and replace removed M2 button classes.
4. **Phase 4: Regression & Release Gate**
   - Re-run `agy-m3 audit . --format sarif` / `--format md` and verify **zero** legacy M2 blockers remain.
   - Run the 10-point `accessibility.md` check (48dp touch targets, deterministic contrast, icon accessible names, focus visibility, 200% scaling, reduced motion) and score the 8-category M3 Self-Audit before sign-off.
