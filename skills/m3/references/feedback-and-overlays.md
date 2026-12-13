# Feedback and Overlays

Use this reference for status, loading, errors, dialogs, sheets, snackbars, and transient UI.

## Snackbar

Use for brief non-blocking feedback tied to a recent event.

- Style using semantic inverse roles: `inverseSurface` container, `inverseOnSurface` text, and `inversePrimary` for an optional single action.
- Keep text concise and include at most one highly relevant action (e.g., Undo).
- Do not use a snackbar for information the user must acknowledge before continuing.
- Do not hide persistent errors only in a transient snackbar.

## Dialog

Use when interruption is justified by:

- a blocking decision,
- confirmation with meaningful or destructive consequences,
- a focused task that cannot remain inline.

Use semantic `scrim` behind modal dialogs, manage keyboard focus predictably, and avoid dialogs for routine explanations or low-value acknowledgements.

## Bottom sheet

Use for supplemental content/actions that remain connected to the current context.

- Modal bottom sheets use `scrim` and return focus on dismiss.
- Standard bottom sheets coexist with background content when side-by-side reference helps.
- Do not stack a sheet on top of another modal surface unless the interaction has a compelling reason and remains understandable.

## Loading and progress

Choose the indicator by duration and measurability:

- **Loading indicator** (M3 Expressive): shape-morphing indicator (contained or uncontained) recommended for **short waits (`< 5 seconds`)** and **pull-to-refresh**, replacing most legacy indeterminate circular spinners.
- **Determinate progress indicator** (linear, circular, or M3 Expressive **wavy**): use whenever completion percentage or step progress is measurable.
- **Indeterminate progress indicator**: use for longer or background operations (`>= 5 seconds`) whose progress cannot be measured.

General loading rules:

- Preserve context during loading whenever possible; avoid blanking the entire screen for local operations.
- Prevent duplicate destructive or transactional submissions while busy.
- Announce meaningful loading state transitions accessibly (`aria-live` / Compose `liveRegion`).
- Respect reduced-motion preferences on shape-morphing and wavy animations.

## Empty states

Explain:

1. what the state means,
2. whether it is expected,
3. the next useful action when one exists.

Do not fill empty states with decorative content that obscures recovery.

## Errors and success

- Place recoverable errors near the affected context using `error` / `errorContainer` + `onErrorContainer` paired with clear icon/text signals.
- Use clear action-oriented recovery and preserve entered user data.
- Success feedback should match the importance of the completed action.
- Do not use color alone.

## Review questions

- Is interruption proportional to importance?
- Is transient feedback used only for transient information?
- Is the right loading/progress pattern chosen for wait duration and measurability?
- Does loading preserve context and prevent duplicate submissions?
- Can the user recover from errors without losing work?
