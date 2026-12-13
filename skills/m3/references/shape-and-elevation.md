# Shape and Elevation

Use this reference when defining containers, component identity, hierarchy, overlap, or expressive shape behavior.

## Shape

Shape is a reusable semantic system, not a collection of arbitrary radii.

### Named corner scale

Define and reuse semantic corner tokens instead of scattered pixel radii:

- `None` (`0dp`)
- `Extra small` (`4dp`)
- `Small` (`8dp`)
- `Medium` (`12dp`)
- `Large` (`16dp`) and `Large increased` (`20dp`)
- `Extra large` (`28dp`) and `Extra large increased` (`32dp`)
- `Extra extra large` (`48dp`)
- `Full` (pill / circle)

### 35-Shape Material Shape Library & shape morphing (M3 Expressive)

- M3 Expressive expands beyond rounded rectangles with a **35-shape geometric and organic library** (`MaterialShapes` in Compose M3) suitable for selective focal accents: loading indicators, avatars, media masks, badges, and expressive visual moments.
- **Shape morphing** is a first-class state token: interactive controls (such as toggle buttons, connected button groups, chips, and split-button menu triggers) can smoothly morph between corner shapes (e.g., round <-> square) on press or selection to communicate state without relying on color alone.

### Shape rules

- Components with the same semantic role should use consistent shape logic.
- Do not maximize corner radius on every component or turn every control into a pill.
- Avoid radii differing by a few pixels without semantic meaning.
- Use abstract/organic library shapes selectively—never on dense forms, text fields, or tabular data where they harm scanability or target recognition.
- Shape morphing must clarify state, stay performant, and respect reduced-motion settings.

## Elevation

Use elevation to communicate physical separation, overlap, or floating hierarchy.

Rules:

- Prefer **surface container roles** (`surfaceContainerLowest` -> `surfaceContainerHighest`) and spacing for routine hierarchy.
- Use shadow elevation only when physical separation or overlap genuinely requires reinforcement (floating toolbars, FABs, menus, dialogs, dragged items).
- Avoid decorative shadows on every card or container.
- Keep elevation transitions consistent across interaction states (default, hover, pressed, dragged).
- Verify elevated surfaces in dark theme where tonal surface shifts carry more visual weight than drop shadows.
- Do not use elevation as a substitute for clear information architecture.

## Containment

Contain content only when grouping is meaningful.

Prefer, in order of visual weight:

1. **Spacing** for simple grouping
2. **Dividers** (`outlineVariant`) for subtle separation
3. **Surface container shifts** (`surfaceContainerLow` / `surfaceContainer`) for distinct regions
4. **Cards** (`filled`, `outlined`, `elevated`) only when a unit genuinely benefits from bounded containment

Avoid nested cards unless inner containment carries a strong, distinct semantic purpose.

## Review questions

- Does every shape difference communicate role or state?
- Are corner tokens reused instead of arbitrary pixel/dp literals?
- Would removing most shadows preserve the hierarchy?
- Are cards used because content is a contained unit rather than because whitespace exists?
- Are 35-shape library silhouettes and shape morphing applied selectively?
