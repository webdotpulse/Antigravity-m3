---
name: m3-tokens
description: "Build, convert, or review a Material Design 3 (M3) semantic design-token and theming system: color roles (Primary, Secondary, Tertiary, Fixed, Surface, Inverse, Scrim, Error), light/dark parity, Standard/Medium/High contrast tiers, state-layer opacities, dynamic color (Material You), 30-style Baseline + Emphasized typography, corner & 35-shape tokens, spring motion tokens, and deterministic WCAG contrast verification via agy-m3."
license: MIT
metadata:
  author: webdotpulse
  version: "2.0.0"
  category: ui
---

# Material Design 3 Semantic Tokens & Theming (`m3-tokens`)

**Invocation:** `/m3-tokens` or `/m3 tokens`

## Reference Files

Load from `../m3/references/` (installed path: `~/.gemini/config/plugins/antigravity-m3/skills/m3/references/`):

- `../m3/references/color-system.md` — Primary, Secondary, Tertiary, Fixed Accent, Surface family, Inverse/Scrim, Error roles, contrast tiers & state-layer opacities
- `../m3/references/typography.md` — 30-style scale (15 Baseline + 15 Emphasized), variable fonts & script-height line scaling
- `../m3/references/shape-and-elevation.md` — named corner scale (`None`–`Full`), 35-shape library, shape morphing & tonal surface vs shadow elevation
- `../m3/references/motion.md` — `MotionScheme` spatial vs critically damped effects spring tokens
- `../m3/references/accessibility.md` — deterministic WCAG 2.2 contrast (`4.5:1` / `3:1` / `7:1` high-contrast) & non-color state signals
- `../m3/references/flutter-and-web.md` — Tailwind CSS v4 `@theme`, Angular Material `--mat-sys-*`, Flutter `ColorScheme`, and DTCG token pipelines

## Deterministic Token, Contrast & Visual Preview Tooling

Never eyeball color contrast ratios or invent arbitrary hex palettes by hand. Use `agy-m3` (substitute `./scripts/agy-m3` inside a local checkout; `scripts\agy-m3.cmd` on native Windows):

```bash
# 1. Verify any foreground/background pair deterministically (hex, rgba alpha-composited, hsl, oklch, named, or Compose 0xAARRGGBB)
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" contrast --fg "#FFFFFF" --bg "#6750A4" --level aa --json

# 2. Generate contrast-verified 44-role M3 token bundles across 6 dynamic variants & 7 formats
#    --format  : css | compose | json | dtcg | tailwind | angular | flutter
#    --variant : tonal-spot | expressive | vibrant | neutral | monochrome | fidelity
#    --contrast: standard | medium | high
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" tokens --seed "#006874" --variant tonal-spot --format css --contrast standard
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" tokens --seed "#006874" --variant expressive --format compose --contrast high
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" tokens --seed "#006874" --format dtcg --out m3.tokens.json
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" tokens --seed "#006874" --format tailwind --out m3-tailwind.css

# 3. Generate a standalone offline HTML specimen (Light/Dark x Standard/Medium/High swatches, WCAG badges, 30-style type, shapes, springs)
"$HOME/.gemini/config/plugins/antigravity-m3/scripts/agy-m3" preview --seed "#006874" --variant tonal-spot --out m3-preview.html
```

*(Note: `agy-m3 tokens` uses a zero-dependency perceptual OKLCH tonal engine with monotonic WCAG 2.2 contrast guarantees—approximating Material Color Utilities' CAM16/HCT solver while running cleanly on Python 3.10+ with zero packages.)*

## Token Architecture Hierarchy

Enforce a three-tier token discipline:

```text
reference / palette tokens  ->  semantic / system roles  ->  component tokens
```

Raw literals (`#6750A4`, `Color(0xFF...)`, `16px`, `12dp`) belong strictly inside the project's theme/token layer — never scattered across screen layouts or individual components.

## Workflow

1. **Map Complete Semantic Color Roles (44 Roles)**
   - **Primary / Secondary / Tertiary:** `role` / `onRole`, `roleContainer` / `onRoleContainer` (keep primary scarce enough to preserve emphasis).
   - **Fixed Accent roles (theme-invariant across light/dark):** `primaryFixed`, `primaryFixedDim`, `onPrimaryFixed`, `onPrimaryFixedVariant` (and `secondaryFixed*` / `tertiaryFixed*`).
   - **Surface hierarchy:** `surface`, `surfaceDim`, `surfaceBright`, `surfaceContainerLowest..Highest`, `onSurface`, `onSurfaceVariant`, `outline`, `outlineVariant`.
   - **Inverse & Scrim:** `inverseSurface`, `inverseOnSurface`, `inversePrimary` (snackbars/inverted overlays), and `scrim` (modal backdrops).
   - **Error:** `error`, `onError`, `errorContainer`, `onErrorContainer`.
   - **State layers:** `hover 0.08`, `focus 0.10`, `pressed 0.10`, `dragged 0.16`, `disabled 0.38` content / `0.12` container.
2. **Verify Light, Dark, Dynamic Color & Contrast Tiers**
   - Verify every foreground/background pair via `agy-m3 contrast` across **light**, **dark**, **Standard**, **Medium contrast**, and **High contrast** modes.
   - Ensure dark mode preserves container hierarchy tonally without leaning on drop shadows.
3. **Define 30-Style Semantic Typography**
   - Map `Display`, `Headline`, `Title`, `Body`, and `Label` (`Large`/`Medium`/`Small`) across **15 Baseline** and **15 Emphasized** styles.
   - Keep most screens to 3–5 active roles; reserve Emphasized styles for focal points and preserve dynamic text scaling and script-height line spacing.
4. **Establish Reusable Shape, Elevation & Spring Tokens**
   - Use the named corner scale (`None`, `Extra small`, `Small`, `Medium`, `Large`, `Large increased`, `Extra large`, `Extra large increased`, `Extra extra large`, `Full`), apply 35-shape library silhouettes and shape morphing selectively, prefer tonal surface shifts over shadows, and separate spatial vs critically damped (`damping = 1.0`) effects springs.
5. **Emit Target-Ready Token Output & Optional Visual Specimen**
   - Generate or refine CSS (`--md-sys-*` with full light/dark + dark high-contrast cascade and typography tracking), Jetpack Compose (`AppLightColorScheme` / `AppDarkColorScheme` / Medium & High contrast + `background`/`surfaceVariant`/`surfaceTint` + `AppShapes` + `AppTypography` + `AppMotionScheme`), Tailwind v4 `@theme`, W3C DTCG `.tokens.json`, Angular Material SCSS, Flutter Dart `ColorScheme`, or JSON via `agy-m3 tokens`, and optionally emit an interactive offline HTML specimen via `agy-m3 preview`.
   - For deep repository token audits, delegate to the `m3-tokens` subagent (and `m3-a11y` for contrast release sign-off).
