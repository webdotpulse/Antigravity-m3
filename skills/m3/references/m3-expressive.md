# Material 3 Expressive

Use this reference when M3 Expressive is requested or clearly appropriate.

M3 Expressive extends Material 3. It is not a separate excuse to ignore M3 semantics, accessibility, or hierarchy.

## Expressive levers

1. **Color** — selective vibrant accents and high-contrast containers (backed by Standard / Medium / High contrast tiers and Fixed accent roles).
2. **Shape** — the **35-shape Material Shape Library** plus **shape morphing** on interactive states (e.g., round <-> square toggles).
3. **Size** — 5 expressive button scales (`XS`–`XL`) and deliberate scale contrast to highlight primary actions.
4. **Motion** — **physics-based spring motion** (`MotionScheme.expressive()`) with bouncy Spatial springs and critically damped Effects springs (`damping = 1.0`).
5. **Containment** — floating toolbars, segmented list items, and expressive containers that isolate key groups.
6. **Typography** — the **15 Emphasized type styles** (part of the 30-style M3 scale) and variable fonts (e.g., Roboto Flex).

## Core expressive components

Core M3 Expressive components (graduated to **stable** in Jetpack Compose Material 3 `1.5.0`; verify availability on Web/other toolkits before assuming out-of-the-box support):

- **Split button** — primary action + attached rotating/morphing menu trigger (`XS`–`XL`).
- **Button groups (Standard & Connected)** — connected groups replace legacy segmented buttons with shape-morphing states.
- **Floating toolbar** — floats above body content (standard or vibrant); may pair with a standard FAB (never an Extended FAB).
- **FAB menu** — 2–6 related secondary actions expanding strictly from a standard FAB.
- **Loading indicator** — shape-morphing indicator for short waits (`< 5s`) and pull-to-refresh.
- **Wavy progress indicators** — expressive linear/circular progress tracks.
- **Segmented list items & nested menus** — cleaner grouping and hierarchical actions.

## Rules

- Use expression to improve **hierarchy, usability, recognition, or emotional clarity**.
- Make important actions easier to spot and reach—not merely more decorative.
- Prefer **1–2 strong expressive moments** per screen over uniform visual intensity.
- Preserve component familiarity: buttons must still read as buttons, navigation as navigation, and selection as selection.
- Keep routine reading, forms, settings, and dense analytical/productivity surfaces calmer unless stronger expression measurably improves scan speed or usability.
- Never let expressive shapes, bounce physics, or vibrant fills violate touch-target sizes, contrast ratios, text scaling, or reduced-motion accessibility.

## Restraint test

Before approving an expressive design, ask:

1. What deserves the user's attention first?
2. Which one or two expressive levers best reinforce that priority?
3. Can routine content remain calm (baseline type, standard surface containers)?
4. Does the UI remain fully understandable if expressive decoration or motion is reduced?
5. Does accessibility remain 100% intact across light, dark, medium, and high contrast modes?

**If everything is expressive, nothing is emphasized.**
