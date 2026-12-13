# Material 3 Color System

Use this reference when defining, reviewing, or translating a UI color system.

## Principle

Color must communicate semantic role and hierarchy. Do not assign colors to components merely because they look attractive in isolation.

## Core role families

### Primary

- `primary` / `onPrimary`: highest-emphasis branded actions and content.
- `primaryContainer` / `onPrimaryContainer`: prominent contained emphasis with lower intensity.
- Do not apply `primary` to large amounts of body text or unrelated containers.

### Secondary

- `secondary` / `onSecondary`: supporting emphasis.
- `secondaryContainer` / `onSecondaryContainer`: supporting contained emphasis.

### Tertiary

- `tertiary` / `onTertiary`: contrasting accent when a third emphasis family is useful.
- `tertiaryContainer` / `onTertiaryContainer`: contained tertiary emphasis.

### Fixed Accent roles (theme-invariant brand tones)

Use fixed accent roles when a container or accent must maintain consistent tonal identity across both light and dark themes (rather than inverting polarity):

- `primaryFixed`, `primaryFixedDim`, `onPrimaryFixed`, `onPrimaryFixedVariant`
- `secondaryFixed`, `secondaryFixedDim`, `onSecondaryFixed`, `onSecondaryFixedVariant`
- `tertiaryFixed`, `tertiaryFixedDim`, `onTertiaryFixed`, `onTertiaryFixedVariant`

### Surface

Use the surface family to establish routine container hierarchy:

- `surface`, `surfaceDim`, `surfaceBright`
- `surfaceContainerLowest`, `surfaceContainerLow`, `surfaceContainer`, `surfaceContainerHigh`, `surfaceContainerHighest`
- `onSurface`, `onSurfaceVariant`
- `outline`, `outlineVariant`

Prefer surface-role changes, spacing, and containment over inventing arbitrary gray cards.

### Inverse & Scrim roles

- `inverseSurface` / `inverseOnSurface`: high-contrast surface flipping the active theme polarity (standard for **snackbars** and inverted overlays).
- `inversePrimary`: accessible primary action color placed directly on `inverseSurface` (e.g., snackbar CTA).
- `scrim`: translucent backdrop layer separating modal sheets/dialogs from background content.

### Error

Use `error`, `onError`, `errorContainer`, and `onErrorContainer` for actual error or destructive semantics. Do not use error colors merely to attract attention.

## User-controlled contrast tiers

Material 3 defines three user-selectable contrast schemes:

- **Standard contrast**: baseline WCAG-aligned tonal separation (`>= 4.5:1` normal text, `>= 3:1` large text/UI graphics).
- **Medium contrast**: widens tonal distance between containers, outlines, and text for users who need clearer hierarchy.
- **High contrast**: maximizes tonal contrast (pushing foregrounds/outlines toward extreme tones and deepening containers) for enhanced accessibility needs.

Custom brand and dynamic schemes must remain legible across light, dark, medium-contrast, and high-contrast modes.

## State layers (interaction opacity tokens)

Material 3 communicates interaction states by overlaying a single semi-transparent **state layer** tinted with the element's content (`on*`) role over its container:

| State | State layer opacity | Notes |
| :--- | :---: | :--- |
| Hover | `0.08` (`8%`) | Pointer hover feedback |
| Focus | `0.10` (`10%`) | Keyboard / programmatic focus (pair with visible focus ring) |
| Pressed | `0.10` (`10%`) | Active press / ripple |
| Dragged | `0.16` (`16%`) | Active drag interaction |
| Disabled | `0.38` content / `0.12` container | Reduced emphasis; never rely on opacity alone when context is ambiguous |

Only one state layer is active at a time.

## Rules

- Pair `on*` roles strictly with their intended background/container roles.
- Use semantic roles in screen specifications instead of raw hex values.
- Literal values belong inside the project's token implementation, not scattered across screens.
- Verify hierarchy and deterministic contrast ratios (e.g. via `agy-m3 contrast`) in light, dark, medium-contrast, and high-contrast themes after brand customization.
- Dynamic color (Material You) is a theme input, not permission to bypass brand or accessibility review.
- Avoid high-chroma color over large areas when it harms readability or hierarchy.
- Do not communicate selected, error, warning, or success state with color alone.
- Do not assume default Material purple is required for Material 3.

## Handoff example

Prefer:

```text
Screen background: surface
Primary text: onSurface
Secondary text: onSurfaceVariant
Primary CTA: primary + onPrimary
Theme-invariant hero badge: primaryFixed + onPrimaryFixed
Section container: surfaceContainer
Subtle divider: outlineVariant
Snackbar: inverseSurface + inverseOnSurface (action: inversePrimary)
Modal backdrop: scrim
Error region: errorContainer + onErrorContainer
```

Avoid raw literals (`#F7F7F7`, `#FFFFFF`, `#6750A4`) in screen specs unless explicitly generated inside the project's token system.

## Review questions

- Is every important color tied to a semantic role?
- Are `on*`, `Fixed`, and `inverse*` content/background pairs intentional and contrast-verified?
- Does dark theme preserve surface container hierarchy without relying on heavy drop shadows?
- Are medium/high contrast tiers and state-layer opacities supported?
- Are selected and error states understandable without color?
- Is primary color scarce enough to preserve emphasis?
