# Adaptive Design

Use this reference for responsive, resizable, tablet, foldable, desktop-sized, or multi-pane Material 3 interfaces.

## Core principle

Design for the **available window**, not a guessed device category.

A single physical device can cross size classes because of rotation, split screen, desktop window resizing, external displays, or folding/unfolding.

## Width planning reference

| Width class | Available width | Typical structural behavior |
| :--- | :---: | :--- |
| **Compact** | `< 600dp` | Single-pane layout; navigation bar |
| **Medium** | `600–839dp` | Navigation rail; bounded readable width; selective 2-pane when justified |
| **Expanded** | `840–1199dp` | Canonical 2-pane (`list-detail`, `supporting pane`) or multi-column `feed` + rail/drawer |
| **Large** | `1200–1599dp` | Richer persistent navigation drawer / wide rail + multi-pane workspace |
| **Extra large** | `>= 1600dp` | High-context multi-pane layout with bounded reading columns |

Treat current official Android adaptive guidance as the source of truth if these ranges change.

## Canonical patterns

### List-detail

Use when users browse a collection and inspect one item.

- **Compact:** one pane at a time with clear back navigation.
- **Expanded / Large / Extra large:** list and detail coexist side by side to preserve browsing continuity.

### Supporting pane

Use when primary content benefits from persistent related tools, inspector panels, or metadata.

- The supporting pane must provide genuine utility, never decorative filler.

### Feed

Use for repeating collections that scale into multi-column grids with additional space.

- Never break logical reading order merely to fill columns.

### Adaptive navigation

Change navigation presentation (`bar` -> `rail` -> `drawer`) when space and ergonomics justify it while preserving destination identity and order.

## Platform adaptive APIs (Android / Jetpack Compose)

- Prefer the **Material 3 Adaptive** library (`androidx.compose.material3.adaptive`) rather than manual `WindowMetricsCalculator` math.
- Use `currentWindowAdaptiveInfo()` (which natively supports `Compact`, `Medium`, `Expanded`, `Large`, and `Extra large` width classes and foldable postures/hinges) paired with:
  - `NavigationSuiteScaffold` for adaptive top-level navigation,
  - `ListDetailPaneScaffold` for canonical list-detail flows,
  - `SupportingPaneScaffold` for primary + supporting content.

## Rules

- Wider layouts must improve context, comparison, or productivity—never merely stretch content.
- Bound readable line lengths on wide windows.
- Preserve selected item, scroll position, form input, and task state across resize/rotation.
- Respect fold/hinge occlusion, display cutouts, system bars, and keyboard/IME insets.
- Test exact breakpoint boundaries, not only ideal device presets.
- Do not assume landscape equals expanded (many phones in landscape remain compact in height).
- Do not hide essential actions when navigation changes form.
- Avoid centering a fixed phone canvas unchanged on desktop widths.

## Review matrix

Test at minimum:

- just below a breakpoint (`599dp`, `839dp`, `1199dp`, `1599dp`),
- exactly at/just above it (`600dp`, `840dp`, `1200dp`, `1600dp`),
- narrow landscape,
- wide desktop window,
- 200% text scaling,
- keyboard/IME visible,
- hardware keyboard and pointer interaction where relevant.
