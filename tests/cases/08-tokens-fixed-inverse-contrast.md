# Evaluation Case: Semantic Color Roles, Fixed/Inverse Tokens & Contrast Tiers

## Prompt

Create a Material Design 3 design-token specification from a brand seed color `#006874` supporting light theme, dark theme, Standard/Medium/High user-controlled contrast modes, a theme-invariant brand highlight badge, a snackbar with an Undo action, modal backdrops, and interactive state layers.

## Expected decisions

- Enforce the three-tier hierarchy (`reference/palette tokens -> semantic/system roles -> component tokens`) with no scattered raw hex values in screens.
- Use **Fixed Accent roles** (`primaryFixed`, `primaryFixedDim`, `onPrimaryFixed`, `onPrimaryFixedVariant`) for the theme-invariant brand badge so its polarity stays consistent across light and dark themes.
- Use **Inverse & Scrim roles**: `inverseSurface`, `inverseOnSurface`, and `inversePrimary` for the snackbar and Undo CTA, and `scrim` for modal backdrops.
- Define M3 **state-layer opacity tokens** (`hover 0.08`, `focus 0.10`, `pressed 0.10`, `dragged 0.16`, `disabled 0.38` content / `0.12` container).
- Verify foreground/background contrast deterministically via `agy-m3 contrast` / `agy-m3 tokens` across light, dark, Standard (`>= 4.5:1`), Medium, and High (`>= 7.0:1`) contrast modes.
- Include the 30-style M3 typography structure (15 Baseline + 15 Emphasized) rather than raw font sizes.

## Failure signals

- Raw hex codes hardcoded directly into component specs without semantic role names.
- Snackbar styled on standard `surface` instead of `inverseSurface` / `inverseOnSurface` / `inversePrimary`.
- Brand badge uses standard `primaryContainer` (which inverts polarity in dark mode) instead of `primaryFixed`.
- Contrast ratios eyeballed or assumed safe without deterministic calculation.
- State layers or Medium/High contrast tiers omitted.
