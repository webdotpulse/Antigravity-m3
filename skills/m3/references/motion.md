# Motion

Use this reference when specifying transitions, feedback, shape morphing, or expressive animation.

## Purpose

Motion must communicate. Use it to:

- connect origin and destination,
- explain hierarchy or state changes,
- acknowledge direct input,
- reveal or hide content,
- preserve spatial continuity during navigation and adaptive layout changes.

## Physics-based spring motion (M3 Expressive)

Modern Material 3 replaces rigid fixed-duration easing curves with a **physics-based spring system** so motion responds naturally to velocity, gestures, interruption, and mid-flight retargeting.

### Motion schemes

- **`MotionScheme.expressive()`** (Expressive): lively, energetic springs with intentional gentle bounce on spatial movements for hero moments and tactile feedback.
- **`MotionScheme.standard()`** (Standard): functional, utilitarian springs with minimal bounce for calm productivity workflows.

### Spring token categories

Material 3 separates springs into two functional families:

1. **Spatial springs** (position, size, scale, shape morphing — may gently overshoot in Expressive):
   - **Fast spatial**: small components (switches, chips, toggle buttons, split button icons) — e.g. Expressive damping `0.6`, stiffness `800`.
   - **Default spatial**: partial-screen transitions (sheets, menus, FAB menus, floating toolbars) — e.g. Expressive damping `0.8`, stiffness `380`.
   - **Slow spatial**: full-screen transitions and large container transforms — e.g. Expressive damping `0.8`, stiffness `200`.
2. **Effects springs** (opacity, color, elevation tint — **never overshoot**, critically damped `damping = 1.0`):
   - **Fast / Default / Slow effects**: critically damped (`1.0`) with graduated stiffness (e.g., `3800` down to `800`) so color and opacity settle cleanly without flicker.

*(Verify current official `m3.material.io` / `androidx.compose.material3` `MotionScheme` parameters before hardcoding exact numeric constants.)*

### Web & cross-platform conversion

On Web or platforms without native spring physics, map spatial and effects spring behaviors to equivalent CSS `linear()` / `cubic-bezier()` easing curves and interruptible transitions rather than rigid linear fades.

## Rules

- Prefer Material `MotionScheme` tokens (`spatial` vs `effects`) over ad-hoc durations.
- Never let opacity or color effects overshoot.
- Keep repeated utility interactions quick and unobtrusive.
- Reserve expressive bounce and shape-morphing motion for focal moments that benefit from tactile clarity.
- Do not animate everything or delay task completion for spectacle.
- Do not make motion the only explanation of state: if removing animation makes the UI incomprehensible, static states are under-designed.
- Always respect reduced-motion preferences (`prefers-reduced-motion: reduce` / OS animator scale): replace large spatial travel or bounce with subtle cross-fades or instant state transitions while preserving meaning.
- Keep spatial transitions consistent with the interface's navigation model.

## Review questions

- What information does this animation communicate?
- Are spatial vs. effects springs separated so color/opacity never bounce?
- Is the motion scheme (`standard` vs. `expressive`) appropriate for the task's density?
- Does reduced motion preserve full comprehension and usability?
- Can the animation be interrupted smoothly mid-gesture?
