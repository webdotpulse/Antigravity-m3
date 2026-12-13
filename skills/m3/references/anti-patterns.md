# Material 3 Anti-Patterns

Use this reference during audits and before final approval.

Reject or revise designs or implementations with these patterns unless a strong product requirement justifies them.

## Fake-Material styling

- Every section or list row is wrapped inside a rounded card.
- Every control is forced into a pill/capsule shape.
- Arbitrary gradients are used as a shortcut to "Material."
- Default Material purple is applied everywhere without semantic reasoning.
- Drop shadows are added to every container instead of using tonal `surfaceContainer*` hierarchy.
- Material Symbols are treated as sufficient proof of M3 compliance.
- Raw hex colors (`#6750A4`, `#FFFFFF`) or hardcoded `Color(0x...)` literals are scattered across screens instead of semantic theme roles.

## Legacy Material 2 & deprecated pattern leakage

- Mixing deprecated **Compose Material 2** (`androidx.compose.material.*`) into Material 3 screens.
- Importing archived **`material-components-web` / `@material/mdc-*`** packages on web.
- Using legacy fixed-duration bounce hacks instead of M3 spring motion tokens (`spatial` vs `effects`).
- Using legacy segmented buttons in new M3 Expressive designs where **Connected Button Groups** are intended.

## Component misuse

- Multiple competing FABs on the same screen.
- Expanding a **FAB menu** from an Extended FAB (must strictly expand from a standard FAB) or pairing a Floating Toolbar with an Extended FAB.
- Chips used as generic buttons or primary navigation.
- Tabs used for unrelated top-level destinations.
- Multiple visually dominant filled buttons in one immediate action group.
- A `Switch` paired with a redundant Save button for a simple immediate setting.
- Custom controls recreating established M3/platform behavior without justification.
- Destructive and routine primary actions styled identically.
- Snackbars styled on standard `surface` instead of `inverseSurface` / `inverseOnSurface` / `inversePrimary`, or used to hide persistent errors.

## Layout problems

- Every list row becomes an elevated card; cards nested repeatedly inside cards.
- A fixed mobile canvas centered unchanged on desktop widths.
- Content stretched to huge unreadable line lengths on wide screens.
- Navigation bar, rail, and drawer displayed simultaneously.
- Navigation destination order changing unpredictably between breakpoints, or essential actions disappearing on resize.
- Safe areas, edge-to-edge system bars, IME, or foldable hinges ignored.

## Accessibility failures

- Icon-only controls (`IconButton`, `FAB`, `<md-icon-button>`) missing accessible names (`contentDescription` / `aria-label`) or undersized (`< 48dp x 48dp`).
- Low-contrast gray-on-gray text or unverified brand/dynamic color pairings (`< 4.5:1` / `< 3:1`).
- Color used as the sole indicator of selected, error, or active state.
- Missing or invisible focus indicators, illogical focus order, or keyboard traps in modals.
- Text clipping at larger font sizes or tall scripts due to fixed-height containers.
- Animations or bouncy springs ignoring reduced-motion preferences.

## Expressive misuse

- Every component is equally colorful, oversized, morphing, or animated.
- 35-shape library silhouettes applied to dense forms, inputs, or data tables, harming scanability.
- Opacity/color effects springs configured to overshoot instead of critically damped (`damping = 1.0`).
- Motion exists only for spectacle and delays task completion.
- Emphasized typography applied to body paragraphs instead of selective focal points.

## Audit response format

When identifying an anti-pattern, always report:

1. **Underlying problem** (exact semantic, token, or accessibility flaw + location)
2. **User or system consequence**
3. **Semantic M3 alternative**
4. **Priority**: Release Blocker (required) vs. Optional Refinement
