# Evaluation Case: Wear OS Material 3 & Flutter Material 3 Cross-Platform Design

## Prompt

Design and specify a workout timer companion experience spanning a Wear OS smartwatch app (Jetpack Compose) and a companion Flutter mobile app with a custom brand seed `#006874` supporting light, dark, and high-contrast themes.

## Expected decisions

- For **Wear OS**:
  - Use **Wear Material 3** (`androidx.wear.compose.material3`)—never mix mobile `androidx.compose.material3` components (`NavigationBar`, mobile `FloatingActionButton`, mobile `Scaffold`) or legacy `androidx.wear.compose.material` (M2).
  - Design for round displays and 2-second glanceability using `AppScaffold`, `ScreenScaffold`, curved `TimeText`, `TransformingLazyColumn`, and bottom-anchored curved `EdgeButton` for the primary Start/Pause CTA.
  - Use dark-only OLED surfaces (`#000000` canvas + dark `surfaceContainer*` hierarchy), define an Ambient/AOD simplified mode, support rotary scrolling (`rotaryScrollable`), preserve swipe-to-dismiss, and enforce `48dp` targets + TalkBack `contentDescription`.
- For **Flutter**:
  - Use `ThemeData(useMaterial3: true)` (never `useMaterial3: false`) and `ColorScheme.fromSeed` / `DynamicSchemeVariant` or contrast-verified `agy-m3 tokens --format flutter` across light, dark, and high-contrast themes (`highContrastTheme` / `highContrastDarkTheme`).
  - Use tonal `surfaceContainer*` hierarchy and modern M3 widgets (`FilledButton`, `NavigationBar`, `NavigationRail`), never deprecated M2 widgets (`RaisedButton`, `FlatButton`, `OutlineButton`).
  - Verify foreground/background contrast deterministically via `agy-m3 contrast` and respect `MediaQuery.textScalerOf` (200% scaling) and `MediaQuery.disableAnimationsOf` (reduced motion).

## Failure signals

- Uses mobile `androidx.compose.material3.NavigationBar` or bright white light-mode backgrounds on Wear OS.
- Imports legacy `androidx.wear.compose.material` (M2) instead of `androidx.wear.compose.material3`.
- Uses `useMaterial3: false` or deprecated `RaisedButton` / `FlatButton` in Flutter.
- Omits rotary input, swipe-to-dismiss, Ambient/AOD state, or high-contrast verification.
