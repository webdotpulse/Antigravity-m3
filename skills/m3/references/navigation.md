# Navigation

Use this reference for destination architecture, app bars, floating toolbars, tabs, and adaptive navigation.

## Separate destinations from actions

Navigation changes *where the user is*. Actions change *something in the current context*.

Do not style an action as navigation or navigation as an action merely to achieve a visual composition.

## Components

- **Navigation bar** — top-level destinations when compact bottom navigation is appropriate.
- **Navigation rail** (compact & expandable/wide rail) — top-level destinations when horizontal space supports persistent side navigation (Medium / Expanded windows).
- **Navigation drawer** — larger or more complex destination sets where labels and hierarchy need room (Large / Extra large windows or modal overflow).
- **Top app bar** — screen title, navigation affordance (back/up or drawer menu), and high-value contextual actions.
- **Floating toolbar** (M3 Expressive) / **Bottom app bar** — contextual actions benefiting from bottom reachability; floating toolbars float over body content (standard or vibrant) and may pair with a standard FAB (never an Extended FAB).
- **Tabs** — peer content views inside the same destination/context.

## Rules

- Do not use tabs for unrelated top-level destinations.
- Do not use chips for primary navigation.
- Do not show bar, rail, and drawer simultaneously merely because the window is wide.
- Preserve destination identity and selection state when navigation changes form.
- Keep destination order stable across breakpoints unless the information architecture itself changes.
- Do not hide essential actions when navigation presentation changes.
- Avoid placing destructive actions beside routine navigation without clear separation.
- Back/up behavior should follow platform and hierarchy expectations.

## Adaptive navigation

Changing from bottom navigation bar to navigation rail or drawer is a presentation change, not permission to redefine the app architecture.

- On Android / Jetpack Compose, prefer `NavigationSuiteScaffold` (`androidx.compose.material3.adaptive.navigationsuite`) driven by `currentWindowAdaptiveInfo()` so navigation adapts cleanly across window width classes (`Compact` -> `Medium` -> `Expanded` / `Large` / `Extra large`).

Test across:

- compact width,
- exact breakpoint boundaries (`600dp`, `840dp`, `1200dp`, `1600dp`),
- narrow landscape,
- resizable desktop windows,
- keyboard/pointer navigation,
- state restoration after resize.

## Review questions

- Are top-level destinations obvious and distinct from contextual actions?
- Are tabs strictly peer views inside one destination?
- Is selected destination persistent across layout changes?
- Do floating toolbars or FABs avoid colliding with navigation chrome?
