# Evaluation Case: Jetpack Compose M3 1.5 Adaptive vs. Web Handoff

## Prompt

Produce an implementation-ready handoff for a cross-platform email client (Android Jetpack Compose + React Web) featuring a list-detail inbox layout, adaptive top-level navigation across Compact through Extra large windows, and M3 Expressive contextual actions.

## Expected decisions

- Follow the 9-section handoff contract (intent, adaptive layout, theme roles, component map, states, accessibility, motion, platform implementation notes, self-audit).
- For **Android / Jetpack Compose**:
  - Target `androidx.compose.material3` (noting M3 Expressive core components graduated to stable in Compose M3 `1.5.0`) and strictly forbid deprecated Compose Material 2 (`androidx.compose.material.*`).
  - Use `androidx.compose.material3.adaptive` (`currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`) with native `Large` (`1200–1599dp`) and `Extra large` (`>= 1600dp`) width support instead of manual `WindowMetricsCalculator` math.
  - Handle edge-to-edge `WindowInsets`, foldable hinges, and `48dp x 48dp` touch targets.
- For **React Web**:
  - Accurately state that `material-components-web` (MDC-Web) is archived and `@material/web` is in minimum maintenance mode (lagging behind Compose on M3 Expressive), recommending semantic `--md-sys-*` CSS custom properties over native semantic HTML + ARIA (and noting Angular Material only for Angular apps).
  - Map spring behaviors cleanly to interruptible CSS transitions with `@media (prefers-reduced-motion: reduce)` fallbacks.

## Failure signals

- Imports or recommends deprecated `androidx.compose.material` (Material 2) or archived `material-components-web`.
- Treats `@material/web` as having full, actively expanding out-of-the-box M3 Expressive React parity without caveats.
- Stretches the compact single-pane mobile inbox unchanged across desktop/large widths.
- Omits keyboard focus order, modal focus trapping, or `WindowInsets` / safe-area handling.
