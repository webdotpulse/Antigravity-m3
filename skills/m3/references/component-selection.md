# Material 3 Component Selection

Use this reference whenever choosing or reviewing controls and content containers.

The governing rule is:

> Choose components by purpose and behavior, not by visual resemblance.

## Actions

| Need | Preferred component | Guidance |
| :--- | :--- | :--- |
| Highest-emphasis action | Filled button | Reserve strongest emphasis for the primary action in a region |
| Important but softer action | Filled tonal button | Use when filled primary would overpower hierarchy |
| Action needing separation | Elevated button | Elevation must serve functional separation |
| Medium-emphasis alternative | Outlined button | Useful beside a stronger primary action |
| Low-emphasis contextual action | Text button | Context already provides containment |
| Compact icon action | Icon button | Icon must be recognizable; always provide an accessible name |
| Dominant frequent screen action | FAB / Extended FAB | Must be important and strongly associated with the screen |
| FAB + 2–6 related secondary actions | **FAB menu** (M3 Expressive) | Must expand strictly from a **standard FAB** (never an Extended FAB); aligns to trailing edge |
| Default action plus related variants | **Split button** (M3 Expressive) | Pairs primary action with attached dropdown icon button (`XS`–`XL`, elevated/filled/tonal/outlined) |
| Coherent multi-button action/choice set | **Button group** (Standard / Connected) | Connected button groups replace legacy segmented buttons for single/multi-select with shape-morphing states |
| Floating contextual actions over content | **Floating toolbar** (M3 Expressive) | Standard or vibrant; floats above body content; may pair with a standard FAB (never Extended FAB) |

Buttons in M3 Expressive support **five size scales (`XS`, `S`, `M`, `L`, `XL`)** and **shape-morphing toggle buttons** (round <-> square) to communicate pressed/selected states clearly. Avoid multiple visually dominant filled actions in the same immediate action group.

## Selection and toggles

| Need | Component |
| :--- | :--- |
| Independent binary setting | Switch |
| Multiple independent selections | Checkbox |
| One mutually exclusive selection | Radio button |
| Compact single/multi-choice set | **Connected button group** (replaces legacy segmented button in M3 Expressive) |
| Filter a collection | Filter chip |
| User-entered entity/tag | Input chip |

A switch should normally take effect immediately. Do not add a redundant Save button for a simple independent switch unless the surrounding experience is explicitly transactional.

## Chips

- **Assist chip** — contextual action related to nearby content.
- **Filter chip** — filtering/selecting criteria.
- **Input chip** — user-provided entities, tags, recipients, or tokens.
- **Suggestion chip** — dynamically suggested response/action.

Do not use chips for primary navigation or as a universal replacement for buttons.

## Content and containment

- **List / Segmented list item** — continuous collection of related items (segmented list items group related rows cleanly in M3 Expressive).
- **Card** — meaningful contained unit with grouped content/actions (`filled`, `elevated`, or `outlined`).
- **Divider** — subtle separation (`outlineVariant`) when spacing is insufficient.
- **Badge** — compact status/count attached to another element.
- **Carousel** — horizontally browsable collection where adjacent preview is useful.
- **Surface** — semantic base for custom containers.

Prefer list items over individually carding every row.

## Inputs

- Filled text field / Outlined text field
- Secure/password field
- Search bar (and search view)
- Dropdown / exposed menu (and nested menus in Compose M3 1.5+)
- Slider
- Date picker / Time picker
- Pull to refresh (paired with M3 Expressive Loading Indicator)

Every input requires a persistent label or accessible name. Error text should explain recovery.

## Feedback and overlays

- **Snackbar** — brief non-blocking feedback on `inverseSurface` / `inverseOnSurface`, optionally one `inversePrimary` action.
- **Dialog** — blocking decision or focused task that deserves interruption.
- **Bottom sheet** — supplemental actions/content connected to current context.
- **Tooltip** — explanation for unfamiliar/unlabeled controls.
- **Loading indicator** (M3 Expressive) — shape-morphing indicator for short waits (`< 5s`) and pull-to-refresh; replaces most indeterminate circular spinners.
- **Progress indicator** — determinate when progress is measurable, indeterminate for longer unknown waits; supports linear, circular, and expressive **wavy** tracks.

Do not use a dialog for routine information that can remain inline. Do not stack modal surfaces.

## Component decision test

Before choosing a component, ask:

1. Is this navigation, action, selection, input, content, or feedback?
2. Is the state immediate or transactional?
3. What is its emphasis relative to nearby controls?
4. Does an established M3/platform control already solve it?
5. What are its disabled, focus, pressed, selected, loading, and error states?
6. Can it be operated and understood accessibly?
