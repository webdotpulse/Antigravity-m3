# Accessibility

Use this reference for every design review. Accessibility is a release requirement, not optional polish.

## Interaction targets

- For Android-oriented touch interfaces, target at least `48dp x 48dp` for interactive touch areas (and WCAG 2.2 minimum target spacing/sizing on web).
- A visible icon may be smaller (`20dp`–`24dp`) while its clickable hit target remains at least `48dp x 48dp`.
- Never pack tiny controls densely without sufficient hit-target separation.

## Contrast & contrast tiers

Use current platform and WCAG 2.2 guidance as the source of truth:

- **Normal / small text:** at least `4.5:1`.
- **Large text and meaningful non-text UI graphics (borders, icons, focus indicators, active controls):** at least `3:1`.
- **User-controlled contrast tiers:** ensure schemes work cleanly across Material 3's **Standard**, **Medium contrast**, and **High contrast** modes in both light and dark themes.
- **Deterministic verification:** never eyeball contrast ratios after brand or dynamic color customization—compute them via `agy-m3 contrast` (or `antigravity-ui`'s contrast checker on web projects).

## Semantics

- Every icon-only control (`IconButton`, `FloatingActionButton`, `<md-icon-button>`, icon `<button>`) requires an explicit accessible name (`contentDescription`, `aria-label`, etc.).
- Decorative imagery should be silenced (`contentDescription = null` / `aria-hidden="true"` / empty `alt=""`) so it does not clutter screen readers.
- Custom components must define role, state, accessible name, focus behavior, and target size.
- State (selected, active, disabled, error, warning, success) must never be communicated by color alone—pair with iconography, shape morphing, text, or semantic attributes.
- Error messages must be perceivable, programmatically associated with affected controls, and preserve user input.

## Focus and keyboard

- Preserve logical focus order across panes, dialogs, sheets, and floating toolbars.
- Make focus clearly visible (pair M3 `0.10` focus state layer with a high-contrast focus indicator).
- Support full keyboard navigation (Tab, Shift+Tab, Arrow keys in button groups/tabs/menus, Enter/Space activation, Escape dismissal) on keyboard-capable platforms.
- Never create keyboard traps; modal overlays (dialogs, modal sheets, FAB menus) must trap focus while open and restore focus to the trigger on dismiss.

## Text and localization

- Support dynamic text scaling (up to `200%`) without clipping, overlapping, or loss of functionality.
- Avoid fixed-height text containers.
- Accommodate longer translated strings, tall language scripts (variable font script-height scaling), and right-to-left (RTL) mirroring.

## Motion

- Respect reduced-motion preferences (`prefers-reduced-motion: reduce` / OS animator duration scale): replace bouncy spatial springs and shape morphing with subtle cross-fades or instant state transitions.
- Never make animation the only explanation of state.
- Avoid rapid flashing, parallax, or continuous spectacle animations that impair comprehension.

## Cognitive and motor considerations

- Use clear, persistent labels and predictable patterns.
- Keep destructive actions explicit, visually distinct, and hard to trigger accidentally.
- Preserve entered data when recoverable validation errors occur and provide concrete recovery paths.

## Accessibility release-gate checklist

Before approval, verify all 10 items:

1. Touch targets (`>= 48dp x 48dp`)
2. Contrast verified deterministically (light, dark, standard/medium/high contrast)
3. Focus visibility and logical focus order
4. Accessible names on every icon-only control
5. Screen-reader semantics & error associations
6. Full keyboard operation & modal focus management
7. Text scaling (`200%`) without clipping
8. Localization / tall-script / RTL resilience
9. Non-color state communication
10. Reduced-motion fallback behavior
