# Wear OS Material Design 3

Use this reference whenever designing, auditing, or handing off a smartwatch / Wear OS interface.

## Core rule

Use **Wear Material 3** (`androidx.wear.compose.material3`). **Never** mix mobile `androidx.compose.material3` components, mobile navigation bars, or mobile spacing onto a Wear OS surface.

## Round-screen ergonomics & glanceability

- Design for **round displays first** (with safe margins so rectangular cards and text never clip along circular bezels).
- Optimize for **2-second glanceability**: one primary goal per screen, short scannable copy, and minimal nested hierarchy.
- Use `AppScaffold` + `ScreenScaffold` with built-in `TimeText` (curved along the top bezel) and a curved `ScrollIndicator` along the trailing edge.
- Reserve full-width horizontal layouts carefully; stack actions vertically along the natural scroll axis.

## Core Wear M3 Expressive components

- **`TransformingLazyColumn`**: Wear M3 scrolling list that smoothly morphs/scales items entering and leaving the curved top/bottom edges of the round viewport.
- **`EdgeButton`**: Bottom-anchored primary action button curved to follow the circular screen edge (preferred over mobile FABs on Wear).
- **Buttons & Selection Controls**: Wear M3 `Button`, `FilledTonalButton`, `OutlinedButton`, `IconButton`, `SwitchButton`, `CheckboxButton`, `RadioButton`, `SplitSwitchButton`, and `SplitCheckboxButton`.
- **Cards**: `AppCard` and `TitleCard` tuned for dark round surfaces—never stack nested mobile cards.
- **Dialogs & Feedback**: `AlertDialog` / `ConfirmationDialog` / `SuccessConfirmationDialog` / `FailureConfirmationDialog` sized for glanceable one-tap confirmation.
- **Progress**: `CircularProgressIndicator` / `SegmentedCircularProgressIndicator` hugging the bezel or framing compact metrics.

## Color & OLED polarity

- Wear OS Material 3 is **dark-theme native** (`background = #000000` true black canvas) so UI blends seamlessly into physical dark watch bezels and conserves OLED battery.
- Establish container hierarchy tonally with dark `surfaceContainerLow` / `surfaceContainer` / `surfaceContainerHigh` rather than drop shadows.
- Support watch-face **dynamic color** where appropriate while verifying contrast deterministically (`>= 4.5:1` text, `>= 3:1` UI graphics) at arm's length and outdoors.
- Design a simplified, low-pixel **Ambient / Always-On Display (AOD)** state for ongoing activities (workouts, timers, navigation) avoiding large filled bright blocks.

## Input & navigation

- Support **rotary input (RSB / rotating bezel)** on every scrollable screen, picker, and stepper (`rotaryScrollable`).
- Preserve native **swipe-to-dismiss** back navigation; avoid horizontal swipe gestures that collide with system back gestures.
- Keep touch targets at least `48dp x 48dp` (Wear fingers obscure small hits easily) with clear separation between adjacent icon buttons.

## Accessibility & motion on Wear

- Never rely on color alone for workout zones, toggles, or status—pair with icons, shape changes, and concise text.
- Provide `contentDescription` on every icon button, `EdgeButton` icon, and status glyph for TalkBack on Wear.
- Respect reduced-motion settings on morphing lists and confirmation animations.
- Support font scaling without clipping critical values (time, heart rate, active CTA labels).

## Anti-patterns on Wear OS

- Importing mobile `androidx.compose.material3` (`NavigationBar`, `Scaffold`, mobile `TopAppBar`, `FloatingActionButton`) or legacy `androidx.wear.compose.material` (M2) in new Wear screens.
- Placing bright white light-mode backgrounds on round OLED watch faces.
- Cramming multi-column mobile dashboards, dense forms, or deep multi-level menus onto a watch screen.
- Forgetting rotary input or blocking swipe-to-dismiss.
