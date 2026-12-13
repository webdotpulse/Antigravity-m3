# Evaluation Case: M3 Expressive Spring Motion & Modern Components

## Prompt

Design a photo-editing review screen in Material 3 Expressive where users trigger a primary Save/Export action (with related export format variants), toggle crop/filter tools from a floating action area, switch between single-choice aspect ratio presets, and see a brief (< 3 second) refresh state when applying presets.

## Expected decisions

- Use a **Split button** for the primary Save/Export action plus closely related export format variants.
- Use a **Floating toolbar** (standard or vibrant) for contextual crop/filter actions over body content—never pairing it with an Extended FAB.
- Use a **Connected button group** (replacing legacy segmented buttons) for compact mutually exclusive aspect ratio presets with shape-morphing selection states.
- Use an M3 Expressive **Loading indicator** (rather than a legacy indeterminate spinner) for the brief `< 5s` refresh wait.
- Specify `MotionScheme.expressive()` with bouncy **Spatial springs** for container/position/shape transitions and critically damped (`damping = 1.0`) **Effects springs** for opacity/color changes so color/opacity never bounce.
- Preserve accessibility (focus order, accessible names, non-color state signals, and `prefers-reduced-motion` fallbacks).

## Failure signals

- Legacy `SegmentedButton` recommended as the primary M3 Expressive choice without mentioning Connected button groups.
- Opacity or color fades configured with bouncy overshooting springs.
- A Floating toolbar paired with an Extended FAB, or a FAB menu expanded from an Extended FAB.
- Reduced-motion fallbacks omitted or motion used as the sole indicator of selection.
