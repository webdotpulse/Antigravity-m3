# Material 3 Typography

Use this reference when defining text hierarchy, content density, scaling, or expressive typography.

## Semantic type scale (30 styles)

Material 3 organizes typography into five semantic groups with `Large`, `Medium`, and `Small` roles across **two sets (30 total styles)**:

- **15 Baseline styles** — default weights and tracking for clear, readable UI hierarchy.
- **15 Emphasized styles** (M3 Expressive) — stronger weight/optical contrast for focal points, active selections, editorial moments, and high-priority hierarchy.

The five semantic groups:

- **Display** — exceptional, highly prominent hero or numeric display text.
- **Headline** — major screen or section hierarchy.
- **Title** — component, toolbar, dialog, or section titles.
- **Body** — reading, prose, and descriptive content.
- **Label** — controls (buttons, tabs, chips), compact metadata, and utility text.

## Variable fonts & script-height adaptation

- M3 Expressive supports variable fonts (such as Roboto Flex) and custom brand font families applied consistently across the scale (including global brand-font theming in Compose Material 3 1.5+).
- Line heights should adapt cleanly to **language script-height categories** (small, medium, large, extra-large scripts) so accented Latin, CJK, Devanagari, Thai, and Arabic scripts never clip vertically.

## Rules

- Choose type by semantic purpose, not by whichever pixel size happens to fit.
- Keep the hierarchy restrained. Most screens need only 3–5 active roles.
- Do not shrink important text to solve layout crowding.
- Do not use placeholder text as the only field label.
- Allow dynamic text scaling (`sp` / `rem`) and localization expansion without clipping.
- Avoid fixed-height text containers that truncate scaled or translated text.
- Treat one-line assumptions as fragile unless content length is guaranteed.
- Keep control labels concise and action-oriented.
- Apply **Emphasized** styles selectively to reinforce hierarchy—not on entire paragraphs or dense forms.
- Dense productivity surfaces should remain calm and fast to scan.

## Hierarchy guidance

A screen should normally establish:

1. Screen or destination identity
2. Major content sections
3. Item/component titles
4. Reading content
5. Metadata and control labels

Do not create hierarchy using font size alone. Combine typography with spacing, surface containment, color roles, and position.

## Expressive typography

When M3 Expressive is appropriate:

- Use Emphasized roles on a small number of high-value moments (hero metrics, key headings, selected states).
- Use scale or weight contrast to improve scan speed and discovery.
- Keep routine forms, settings, and dense data tables on calm baseline styles.
- Preserve text recognition and natural reading order.

## Review questions

- Can a user identify the screen and primary section hierarchy at a glance?
- Are type roles semantic (Baseline vs. Emphasized) rather than arbitrary pixel sizes?
- Does the design survive 200% text scaling and tall-script localization without clipping?
- Is expressive/emphasized typography clarifying hierarchy rather than competing with content?
