#!/usr/bin/env python3
"""Zero-dependency standalone HTML visual preview generator for Material Design 3 semantic token systems."""
from __future__ import annotations

import html
import json
from typing import Any

from m3_tokens import (
    MOTION_SPRINGS,
    SHAPE_SCALE,
    STATE_LAYERS,
    TYPOGRAPHY_SCALE,
    contrast_ratio,
    generate_color_scheme,
    parse_color,
    rgb_to_hex,
    verify_scheme_contrast,
)

ROLE_GROUPS: list[tuple[str, list[tuple[str, str]]]] = [
    (
        "Core Accents",
        [
            ("primary", "onPrimary"),
            ("primaryContainer", "onPrimaryContainer"),
            ("secondary", "onSecondary"),
            ("secondaryContainer", "onSecondaryContainer"),
            ("tertiary", "onTertiary"),
            ("tertiaryContainer", "onTertiaryContainer"),
            ("error", "onError"),
            ("errorContainer", "onErrorContainer"),
        ],
    ),
    (
        "Fixed Accents (Theme-Invariant)",
        [
            ("primaryFixed", "onPrimaryFixed"),
            ("primaryFixedDim", "onPrimaryFixedVariant"),
            ("secondaryFixed", "onSecondaryFixed"),
            ("secondaryFixedDim", "onSecondaryFixedVariant"),
            ("tertiaryFixed", "onTertiaryFixed"),
            ("tertiaryFixedDim", "onTertiaryFixedVariant"),
        ],
    ),
    (
        "Surface Hierarchy & Outlines",
        [
            ("surface", "onSurface"),
            ("surfaceDim", "onSurface"),
            ("surfaceBright", "onSurface"),
            ("surfaceContainerLowest", "onSurface"),
            ("surfaceContainerLow", "onSurface"),
            ("surfaceContainer", "onSurface"),
            ("surfaceContainerHigh", "onSurface"),
            ("surfaceContainerHighest", "onSurfaceVariant"),
            ("outline", "surface"),
            ("outlineVariant", "surface"),
        ],
    ),
    (
        "Inverse & Scrim",
        [
            ("inverseSurface", "inverseOnSurface"),
            ("inverseSurface", "inversePrimary"),
            ("scrim", "inverseOnSurface"),
        ],
    ),
]


def _build_preview_payload(
    seed_hex: str,
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> dict[str, Any]:
    schemes: dict[str, dict[str, Any]] = {}
    for tier in ("standard", "medium", "high"):
        schemes[tier] = {}
        for mode in ("light", "dark"):
            data = generate_color_scheme(seed_hex, mode, tier, variant, secondary_hex, tertiary_hex, error_hex)
            ver = verify_scheme_contrast(data, tier)
            pairs_info: list[dict[str, Any]] = []
            for group_name, pairs in ROLE_GROUPS:
                for bg_role, fg_role in pairs:
                    if bg_role in ("outline", "outlineVariant"):
                        # Show outline against surface background
                        ratio = round(contrast_ratio(data[bg_role], data[fg_role]), 2)
                        pairs_info.append(
                            {
                                "group": group_name,
                                "role": bg_role,
                                "onRole": fg_role,
                                "bg": data[bg_role],
                                "fg": data[fg_role],
                                "ratio": ratio,
                                "isOutline": True,
                            }
                        )
                    else:
                        ratio = round(contrast_ratio(data[fg_role], data[bg_role]), 2)
                        pairs_info.append(
                            {
                                "group": group_name,
                                "role": bg_role,
                                "onRole": fg_role,
                                "bg": data[bg_role],
                                "fg": data[fg_role],
                                "ratio": ratio,
                                "isOutline": False,
                            }
                        )
            schemes[tier][mode] = {
                "roles": data,
                "verification": ver,
                "swatches": pairs_info,
            }
    return {
        "seed": rgb_to_hex(parse_color(seed_hex)),
        "variant": variant,
        "schemes": schemes,
    }


def generate_preview_html(
    seed_hex: str,
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    """Build a standalone, zero-dependency HTML visual preview for an M3 token system."""
    payload = _build_preview_payload(seed_hex, variant, secondary_hex, tertiary_hex, error_hex)
    seed_safe = html.escape(payload["seed"])
    variant_safe = html.escape(variant)
    # Safely serialize JSON for embedding inside a <script> tag
    payload_json = json.dumps(payload).replace("</", "<\\/")

    shape_cards = []
    for name, radius in SHAPE_SCALE.items():
        shape_cards.append(
            f'<div class="shape-card"><div class="shape-box" style="border-radius:{html.escape(radius)}"></div>'
            f'<div class="meta"><strong>{html.escape(name)}</strong><span>{html.escape(radius)}</span></div></div>'
        )

    state_cards = []
    for state_name, opacity in STATE_LAYERS.items():
        pct = int(round(opacity * 100))
        state_cards.append(
            f'<div class="state-card">'
            f'<div class="state-chip" style="--sl:{opacity}"><span>{html.escape(state_name)}</span></div>'
            f'<div class="meta"><strong>{pct}%</strong><span>opacity {opacity}</span></div></div>'
        )

    type_rows = []
    for role, base in TYPOGRAPHY_SCALE["baseline"].items():
        emph = TYPOGRAPHY_SCALE["emphasized"][role]
        type_rows.append(
            f"<tr>"
            f"<td><code>{html.escape(role)}</code></td>"
            f'<td style="font-size:{base["size"]};line-height:{base["lineHeight"]};font-weight:{base["weight"]};letter-spacing:{base["tracking"]}">Baseline Ag</td>'
            f'<td style="font-size:{emph["size"]};line-height:{emph["lineHeight"]};font-weight:{emph["weight"]};letter-spacing:{emph["tracking"]}">Emphasized Ag</td>'
            f'<td><code>{base["size"]} / {base["lineHeight"]}</code><br><small>w {base["weight"]} &rarr; {emph["weight"]}, track {base["tracking"]}</small></td>'
            f"</tr>"
        )

    spring_rows = []
    for scheme_name, springs in MOTION_SPRINGS.items():
        for sp_name, params in springs.items():
            kind = "Effects (critically damped, zero overshoot)" if "effects" in sp_name else "Spatial (position/size/shape)"
            spring_rows.append(
                f"<tr><td><code>{html.escape(scheme_name)}</code></td>"
                f"<td><code>{html.escape(sp_name)}</code></td>"
                f"<td>{params['damping']}</td><td>{params['stiffness']}</td>"
                f"<td>{kind}</td></tr>"
            )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Antigravity M3 Token Specimen — {seed_safe} ({variant_safe})</title>
<style>
  :root {{
    --bg: #FAF9FC; --fg: #1C1B1F; --fg-var: #49454F; --card: #F3EFF7; --card-hi: #EAE4F0;
    --border: #CAC4D0; --primary: #6750A4; --on-primary: #FFFFFF; --pri-cont: #EADDFF; --on-pri-cont: #21005D;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--fg); line-height: 1.5; padding: 24px;
    transition: background-color 180ms ease, color 180ms ease;
  }}
  header {{
    max-width: 1200px; margin: 0 auto 24px; padding: 20px 24px;
    background: var(--card); border: 1px solid var(--border); border-radius: 20px;
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
  }}
  h1 {{ margin: 0; font-size: 1.5rem; font-weight: 600; }}
  h2 {{ margin: 32px 0 12px; font-size: 1.25rem; font-weight: 600; }}
  h3 {{ margin: 20px 0 10px; font-size: 0.95rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--fg-var); }}
  main {{ max-width: 1200px; margin: 0 auto; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .seg-group {{ display: inline-flex; background: var(--card-hi); padding: 4px; border-radius: 999px; gap: 4px; }}
  .seg-group button {{
    border: 0; background: transparent; color: var(--fg); padding: 8px 14px; border-radius: 999px;
    font: inherit; font-size: 0.875rem; font-weight: 500; cursor: pointer; min-height: 36px;
  }}
  .seg-group button[aria-pressed="true"] {{ background: var(--primary); color: var(--on-primary); }}
  .seg-group button:focus-visible {{ outline: 2px solid var(--primary); outline-offset: 2px; }}
  .summary-pill {{
    display: inline-flex; gap: 12px; align-items: center; padding: 8px 14px;
    border-radius: 12px; background: var(--pri-cont); color: var(--on-pri-cont); font-size: 0.875rem; font-weight: 500;
  }}
  .swatch-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 12px; }}
  .swatch {{
    border-radius: 16px; padding: 14px; border: 1px solid var(--border);
    display: flex; flex-direction: column; justify-content: space-between; min-height: 112px;
  }}
  .swatch-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }}
  .swatch-title {{ font-weight: 600; font-size: 0.9rem; }}
  .swatch-sub {{ font-size: 0.78rem; opacity: 0.88; margin-top: 2px; }}
  .swatch-foot {{ display: flex; justify-content: space-between; align-items: center; font-size: 0.75rem; margin-top: 12px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  .badge {{ padding: 2px 7px; border-radius: 999px; font-weight: 700; font-size: 0.7rem; background: rgba(0,0,0,0.16); }}
  .row-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }}
  .shape-card, .state-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 14px;
    display: flex; flex-direction: column; align-items: center; gap: 10px; text-align: center;
  }}
  .shape-box {{ width: 64px; height: 64px; background: var(--pri-cont); border: 2px solid var(--primary); }}
  .state-chip {{
    position: relative; width: 100%; height: 48px; border-radius: 12px; overflow: hidden;
    background: var(--pri-cont); color: var(--on-pri-cont); display: grid; place-items: center; font-weight: 600; font-size: 0.82rem;
  }}
  .state-chip::after {{ content: ""; position: absolute; inset: 0; background: var(--on-pri-cont); opacity: var(--sl); }}
  .state-chip span {{ position: relative; z-index: 1; }}
  .meta {{ display: flex; flex-direction: column; font-size: 0.78rem; color: var(--fg-var); }}
  .meta strong {{ color: var(--fg); }}
  .table-wrap {{ overflow-x: auto; background: var(--card); border: 1px solid var(--border); border-radius: 16px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
  th, td {{ text-align: left; padding: 12px 14px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
  th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--fg-var); }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82rem; }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }}
  }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Antigravity M3 Token Specimen</h1>
    <div style="font-size:0.88rem;color:var(--fg-var)">
      Seed <code>{seed_safe}</code> &middot; Variant <code>{variant_safe}</code> &middot; 44 Semantic Color Roles &middot; WCAG 2.2 Verified
    </div>
  </div>
  <div class="controls">
    <div class="seg-group" role="group" aria-label="Color mode">
      <button type="button" data-mode="light" aria-pressed="true">Light</button>
      <button type="button" data-mode="dark" aria-pressed="false">Dark</button>
    </div>
    <div class="seg-group" role="group" aria-label="Contrast tier">
      <button type="button" data-tier="standard" aria-pressed="true">Standard</button>
      <button type="button" data-tier="medium" aria-pressed="false">Medium</button>
      <button type="button" data-tier="high" aria-pressed="false">High</button>
    </div>
    <div class="summary-pill" id="verify-pill">Loading...</div>
  </div>
</header>

<main>
  <section id="color-sections"></section>

  <h2>State-Layer Opacity Tokens</h2>
  <div class="row-grid">{"".join(state_cards)}</div>

  <h2>Named Corner Shape Scale</h2>
  <div class="row-grid">{"".join(shape_cards)}</div>

  <h2>Typography Scale (30 Styles: 15 Baseline + 15 Emphasized)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Role</th><th>Baseline</th><th>Emphasized</th><th>Spec</th></tr></thead>
      <tbody>{"".join(type_rows)}</tbody>
    </table>
  </div>

  <h2>Motion Spring Physics (Spatial vs. Critically Damped Effects)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Scheme</th><th>Spring Token</th><th>Damping</th><th>Stiffness</th><th>Behavior</th></tr></thead>
      <tbody>{"".join(spring_rows)}</tbody>
    </table>
  </div>
</main>

<script>
const DATA = {payload_json};
let state = {{ mode: "light", tier: "standard" }};

function render() {{
  const bundle = DATA.schemes[state.tier][state.mode];
  const r = bundle.roles;
  const root = document.documentElement.style;
  root.setProperty("--bg", r.surface);
  root.setProperty("--fg", r.onSurface);
  root.setProperty("--fg-var", r.onSurfaceVariant);
  root.setProperty("--card", r.surfaceContainer);
  root.setProperty("--card-hi", r.surfaceContainerHigh);
  root.setProperty("--border", r.outlineVariant);
  root.setProperty("--primary", r.primary);
  root.setProperty("--on-primary", r.onPrimary);
  root.setProperty("--pri-cont", r.primaryContainer);
  root.setProperty("--on-pri-cont", r.onPrimaryContainer);

  const v = bundle.verification;
  document.getElementById("verify-pill").textContent =
    (v.passed ? "PASS" : "FAIL") + " · " + v.checked_pairs + " pairs · min " + v.min_ratio + ":1";

  const grouped = {{}};
  for (const sw of bundle.swatches) {{
    (grouped[sw.group] = grouped[sw.group] || []).push(sw);
  }}
  const host = document.getElementById("color-sections");
  host.innerHTML = "";
  for (const [groupName, items] of Object.entries(grouped)) {{
    const h = document.createElement("h3");
    h.textContent = groupName;
    host.appendChild(h);
    const grid = document.createElement("div");
    grid.className = "swatch-grid";
    for (const sw of items) {{
      const card = document.createElement("div");
      card.className = "swatch";
      card.style.background = sw.isOutline ? r.surface : sw.bg;
      card.style.color = sw.isOutline ? r.onSurface : sw.fg;
      if (sw.isOutline) {{
        card.style.border = "3px solid " + sw.bg;
      }}
      const level = sw.ratio >= 7 ? "AAA" : (sw.ratio >= 4.5 ? "AA" : (sw.ratio >= 3 ? "AA-UI" : "LOW"));
      card.innerHTML =
        `<div class="swatch-head"><div><div class="swatch-title">${{sw.role}}</div>` +
        `<div class="swatch-sub">${{sw.isOutline ? "border on " + sw.onRole : sw.onRole}}</div></div>` +
        `<span class="badge">${{sw.ratio}}:1 ${{level}}</span></div>` +
        `<div class="swatch-foot"><span>${{sw.bg}}</span><span>${{sw.fg}}</span></div>`;
      grid.appendChild(card);
    }}
    host.appendChild(grid);
  }}

  document.querySelectorAll("[data-mode]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.mode === state.mode)));
  document.querySelectorAll("[data-tier]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.tier === state.tier)));
}}

document.querySelectorAll("[data-mode]").forEach(b => b.addEventListener("click", () => {{ state.mode = b.dataset.mode; render(); }}));
document.querySelectorAll("[data-tier]").forEach(b => b.addEventListener("click", () => {{ state.tier = b.dataset.tier; render(); }}));
render();
</script>
</body>
</html>
"""
