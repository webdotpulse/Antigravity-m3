---
name: m3-adaptive
description: "Design or review Material Design 3 (M3) adaptive layouts, window size classes (Compact, Medium, Expanded, Large, Extra large), canonical multi-pane patterns (list-detail, supporting pane, feed), Compose Material 3 Adaptive scaffolds (NavigationSuiteScaffold, ListDetailPaneScaffold, SupportingPaneScaffold), adaptive navigation (bar, rail, drawer, floating toolbar, tabs), foldables, safe areas, insets, and spacing."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 Adaptive Layouts & Navigation (`m3-adaptive`)

**Invocation:** `/m3-adaptive` or `/m3 adaptive`

## Reference Files

Load from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- `../m3/references/adaptive-design.md` — window size classes, canonical patterns, Compose Material 3 Adaptive APIs, foldables, state preservation & breakpoint matrix
- `../m3/references/navigation.md` — separating destinations from actions, bar/rail/drawer, `NavigationSuiteScaffold`, top app bars, floating toolbars & tabs
- `../m3/references/spacing-and-layout.md` — 4dp spacing rhythm, alignment axes, readable line widths, safe areas, cutouts & IME
- `../m3/references/accessibility.md` — keyboard/pointer navigation, focus order across panes & 200% text scaling
- `../m3/references/wear-os.md` — round-screen smartwatch adaptation (`androidx.wear.compose.material3`, rotary input, `EdgeButton`) when targeting Wear OS

## Core Adaptive Principle

Design for the **available window**, never a guessed device category. A single physical device crosses width classes on rotation, split screen, desktop window resizing, external displays, or folding/unfolding.

| Width Class | Available Width | Structural Guidance |
| :--- | :---: | :--- |
| **Compact** | `< 600dp` | Single-pane focus; bottom navigation bar when appropriate |
| **Medium** | `600–839dp` | Transition to navigation rail; bound readable widths; selective 2-pane when justified |
| **Expanded** | `840–1199dp` | Canonical multi-pane (`list-detail`, `supporting pane`, multi-column `feed`) + rail/drawer |
| **Large** | `1200–1599dp` | Richer persistent navigation drawer / wide rail + multi-pane workspace |
| **Extra large** | `>= 1600dp` | High-context multi-pane layout; never stretched phone chrome or runaway line lengths |

*(Verify current official Android adaptive guidance if window size class ranges evolve.)*

## Workflow

1. **Separate Top-Level Destinations From Contextual Actions**
   - Navigation changes *where the user is*; actions change *something in the current context*.
   - Use **Navigation bar** (compact), **Navigation rail** (compact/wide, medium/expanded), or **Navigation drawer** (large/extra-large or complex hierarchies) for top-level destinations.
   - Use **Tabs** strictly for peer views inside the same destination — never for unrelated top-level destinations; never use chips as primary navigation.
   - Use **Floating toolbars** (M3 Expressive) or top/bottom app bars for contextual actions without colliding with navigation chrome.
   - Never display bar, rail, and drawer simultaneously; keep destination identity, order, and selection state persistent across breakpoints.
2. **Choose Canonical Adaptive Patterns & Scaffolds**
   - **List-detail:** browse a collection and inspect one item (single pane on compact; side-by-side panes on wider windows).
   - **Supporting pane:** primary content paired with genuinely useful related tools/inspector metadata (never filler).
   - **Feed:** repeating items scaling into multi-column grids while preserving natural reading order.
   - On Android / Jetpack Compose, prefer `androidx.compose.material3.adaptive` (`currentWindowAdaptiveInfo()`, `NavigationSuiteScaffold`, `ListDetailPaneScaffold`, `SupportingPaneScaffold`) with native `Large` / `Extra large` width support rather than manual `WindowMetricsCalculator` math.
3. **Define Spacing, Safe Areas & Hardware Geometry**
   - Use a coherent spacing scale (4dp baseline for Android-oriented custom layout values) and align related content to stable visual axes.
   - Prefer spacing before containers; bound readable line lengths on wide windows.
   - Account explicitly for edge-to-edge system bars, window insets, display cutouts, keyboard/IME occlusion, and foldable hinges/tabletop posture.
   - Preserve selected item, scroll position, and in-progress form input across resize/rotation.
4. **Verify Against the Breakpoint & Input Review Matrix**
   - Check: just below each breakpoint (`599dp`, `839dp`, `1199dp`, `1599dp`), exactly at/above each breakpoint (`600dp`, `840dp`, `1200dp`, `1600dp`), narrow landscape, wide desktop window, 200% text scaling, keyboard/IME open, and hardware keyboard/pointer navigation.
   - For deep architecture reviews across multi-screen codebases, delegate to the `m3-architect` subagent.
