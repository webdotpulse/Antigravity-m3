# Evaluation Case: Material 2 to Material 3 & Expressive Migration

## Prompt

Plan and guide a migration for an existing Android Jetpack Compose app using `androidx.compose.material` (`BottomNavigation`, `ScaffoldState`, `MaterialTheme.colors`, `LocalElevationOverlay`, `SingleChoiceSegmentedButtonRow`) and a companion Angular web portal still importing `material-components-web` and `mat-legacy-*` classes.

## Expected decisions

- Start with a deterministic inventory via `agy-m3 audit . --format md` (or `--format sarif`) to locate every M2 dependency, import, contrast bug, and accessibility blocker.
- Establish the semantic M3 token layer first (`agy-m3 tokens --format compose` / `--format angular`) before migrating individual screens, explicitly setting `background`, `onBackground`, `surfaceVariant`, and `surfaceTint` on Compose so unmigrated components never fall back to default purple.
- Map Compose M2 -> M3 1.5+ cleanly: `MaterialTheme.colors` -> `MaterialTheme.colorScheme` + tonal `surfaceContainer*` hierarchy (replacing `LocalElevationOverlay`), `BottomNavigation` -> `NavigationBar` / `NavigationSuiteScaffold`, `ScaffoldState` -> `SnackbarHostState`, `SingleChoiceSegmentedButtonRow` -> Connected `ButtonGroup` (when M3 Expressive is desired), and note `androidx.compose.material.icons` remains valid.
- Convert screens/modules atomically without mixing M2 and M3 widgets inside the same screen file.
- For Angular: remove archived `material-components-web`, `@angular/material/legacy-*`, and `.mat-legacy-*`, migrating to `@angular/material` M3 (`mat.theme(...)` and `--mat-sys-*` system variables).
- Finish with a regression gate verifying zero M2 blockers, light/dark/high-contrast parity, and the 10-point accessibility checklist.

## Failure signals

- Recommends leaving `androidx.compose.material:material` or `material-components-web` in place while merely restyling colors/radii.
- Mixes `androidx.compose.material.Text` and `androidx.compose.material3.Text` in the same screen without warning.
- Flags `androidx.compose.material.icons` as deprecated Material 2.
- Recommends `@material/web` over Angular Material for an existing Angular application without explaining tradeoffs.
