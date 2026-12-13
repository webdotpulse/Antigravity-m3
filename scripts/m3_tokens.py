#!/usr/bin/env python3
"""Zero-dependency Material Design 3 color engine, OKLCH tonal derivation, WCAG 2.2 contrast, and multi-target token scaffolder.

Note on color space: This zero-dependency engine uses perceptual OKLCH tonal
derivation with monotonic WCAG 2.2 contrast enforcement rather than Material
Color Utilities' full CAM16/HCT solver. It guarantees deterministic WCAG
contrast across all 44 semantic M3 roles, light/dark polarity, 6 dynamic
scheme variants, and Standard / Medium / High contrast tiers on Python 3.10+.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

# Supported dynamic scheme variants (aligned to Material 3 dynamic scheme concepts)
SCHEME_VARIANTS: tuple[str, ...] = (
    "tonal-spot",
    "expressive",
    "vibrant",
    "neutral",
    "monochrome",
    "fidelity",
)

# Common CSS Level 4 named colors for contrast auditing & CLI ergonomics
CSS_NAMED_COLORS: dict[str, tuple[int, int, int, float]] = {
    "transparent": (0, 0, 0, 0.0),
    "black": (0, 0, 0, 1.0),
    "white": (255, 255, 255, 1.0),
    "red": (255, 0, 0, 1.0),
    "green": (0, 128, 0, 1.0),
    "blue": (0, 0, 255, 1.0),
    "yellow": (255, 255, 0, 1.0),
    "cyan": (0, 255, 255, 1.0),
    "aqua": (0, 255, 255, 1.0),
    "magenta": (255, 0, 255, 1.0),
    "fuchsia": (255, 0, 255, 1.0),
    "gray": (128, 128, 128, 1.0),
    "grey": (128, 128, 128, 1.0),
    "darkgray": (169, 169, 169, 1.0),
    "darkgrey": (169, 169, 169, 1.0),
    "lightgray": (211, 211, 211, 1.0),
    "lightgrey": (211, 211, 211, 1.0),
    "dimgray": (105, 105, 105, 1.0),
    "dimgrey": (105, 105, 105, 1.0),
    "slategray": (112, 128, 144, 1.0),
    "slategrey": (112, 128, 144, 1.0),
    "silver": (192, 192, 192, 1.0),
    "maroon": (128, 0, 0, 1.0),
    "olive": (128, 128, 0, 1.0),
    "lime": (0, 255, 0, 1.0),
    "teal": (0, 128, 128, 1.0),
    "navy": (0, 0, 128, 1.0),
    "purple": (128, 0, 128, 1.0),
    "orange": (255, 165, 0, 1.0),
    "rebeccapurple": (102, 51, 153, 1.0),
}

# Official M3 state-layer opacity tokens
STATE_LAYERS: dict[str, float] = {
    "hover": 0.08,
    "focus": 0.10,
    "pressed": 0.10,
    "dragged": 0.16,
    "disabledContent": 0.38,
    "disabledContainer": 0.12,
}

# Named M3 corner shape scale (dp / px equivalents)
SHAPE_SCALE: dict[str, str] = {
    "none": "0px",
    "extra-small": "4px",
    "small": "8px",
    "medium": "12px",
    "large": "16px",
    "large-increased": "20px",
    "extra-large": "28px",
    "extra-large-increased": "32px",
    "extra-extra-large": "48px",
    "full": "9999px",
}

# M3 Expressive physics-based spring tokens (spatial vs critically damped effects)
MOTION_SPRINGS: dict[str, dict[str, dict[str, float]]] = {
    "expressive": {
        "fast-spatial": {"damping": 0.6, "stiffness": 800.0},
        "default-spatial": {"damping": 0.8, "stiffness": 380.0},
        "slow-spatial": {"damping": 0.8, "stiffness": 200.0},
        "fast-effects": {"damping": 1.0, "stiffness": 3800.0},
        "default-effects": {"damping": 1.0, "stiffness": 1600.0},
        "slow-effects": {"damping": 1.0, "stiffness": 800.0},
    },
    "standard": {
        "fast-spatial": {"damping": 0.9, "stiffness": 1400.0},
        "default-spatial": {"damping": 0.9, "stiffness": 700.0},
        "slow-spatial": {"damping": 0.9, "stiffness": 300.0},
        "fast-effects": {"damping": 1.0, "stiffness": 3800.0},
        "default-effects": {"damping": 1.0, "stiffness": 1600.0},
        "slow-effects": {"damping": 1.0, "stiffness": 800.0},
    },
}

# 30-style M3 Typography Scale (15 Baseline + 15 Emphasized)
TYPOGRAPHY_SCALE: dict[str, dict[str, dict[str, str | int]]] = {
    "baseline": {
        "display-large": {"size": "3.5625rem", "lineHeight": "4rem", "weight": 400, "tracking": "-0.015625rem"},
        "display-medium": {"size": "2.8125rem", "lineHeight": "3.25rem", "weight": 400, "tracking": "0rem"},
        "display-small": {"size": "2.25rem", "lineHeight": "2.75rem", "weight": 400, "tracking": "0rem"},
        "headline-large": {"size": "2rem", "lineHeight": "2.5rem", "weight": 400, "tracking": "0rem"},
        "headline-medium": {"size": "1.75rem", "lineHeight": "2.25rem", "weight": 400, "tracking": "0rem"},
        "headline-small": {"size": "1.5rem", "lineHeight": "2rem", "weight": 400, "tracking": "0rem"},
        "title-large": {"size": "1.375rem", "lineHeight": "1.75rem", "weight": 400, "tracking": "0rem"},
        "title-medium": {"size": "1rem", "lineHeight": "1.5rem", "weight": 500, "tracking": "0.009375rem"},
        "title-small": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 500, "tracking": "0.00625rem"},
        "body-large": {"size": "1rem", "lineHeight": "1.5rem", "weight": 400, "tracking": "0.03125rem"},
        "body-medium": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 400, "tracking": "0.015625rem"},
        "body-small": {"size": "0.75rem", "lineHeight": "1rem", "weight": 400, "tracking": "0.025rem"},
        "label-large": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 500, "tracking": "0.00625rem"},
        "label-medium": {"size": "0.75rem", "lineHeight": "1rem", "weight": 500, "tracking": "0.03125rem"},
        "label-small": {"size": "0.6875rem", "lineHeight": "1rem", "weight": 500, "tracking": "0.03125rem"},
    },
    "emphasized": {
        "display-large": {"size": "3.5625rem", "lineHeight": "4rem", "weight": 500, "tracking": "-0.015625rem"},
        "display-medium": {"size": "2.8125rem", "lineHeight": "3.25rem", "weight": 500, "tracking": "0rem"},
        "display-small": {"size": "2.25rem", "lineHeight": "2.75rem", "weight": 500, "tracking": "0rem"},
        "headline-large": {"size": "2rem", "lineHeight": "2.5rem", "weight": 500, "tracking": "0rem"},
        "headline-medium": {"size": "1.75rem", "lineHeight": "2.25rem", "weight": 500, "tracking": "0rem"},
        "headline-small": {"size": "1.5rem", "lineHeight": "2rem", "weight": 500, "tracking": "0rem"},
        "title-large": {"size": "1.375rem", "lineHeight": "1.75rem", "weight": 500, "tracking": "0rem"},
        "title-medium": {"size": "1rem", "lineHeight": "1.5rem", "weight": 600, "tracking": "0.009375rem"},
        "title-small": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 600, "tracking": "0.00625rem"},
        "body-large": {"size": "1rem", "lineHeight": "1.5rem", "weight": 500, "tracking": "0.03125rem"},
        "body-medium": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 500, "tracking": "0.015625rem"},
        "body-small": {"size": "0.75rem", "lineHeight": "1rem", "weight": 500, "tracking": "0.025rem"},
        "label-large": {"size": "0.875rem", "lineHeight": "1.25rem", "weight": 600, "tracking": "0.00625rem"},
        "label-medium": {"size": "0.75rem", "lineHeight": "1rem", "weight": 600, "tracking": "0.03125rem"},
        "label-small": {"size": "0.6875rem", "lineHeight": "1rem", "weight": 600, "tracking": "0.03125rem"},
    },
}

# Semantic role pairs checked during theme validation: (fg_role, bg_role, kind: "text" | "ui")
ROLE_CONTRAST_PAIRS: list[tuple[str, str, str]] = [
    ("onPrimary", "primary", "text"),
    ("onPrimaryContainer", "primaryContainer", "text"),
    ("onSecondary", "secondary", "text"),
    ("onSecondaryContainer", "secondaryContainer", "text"),
    ("onTertiary", "tertiary", "text"),
    ("onTertiaryContainer", "tertiaryContainer", "text"),
    ("onError", "error", "text"),
    ("onErrorContainer", "errorContainer", "text"),
    # Accent text directly on surfaces (TextButton, OutlinedButton, active tab, helper error text)
    ("primary", "surface", "text"),
    ("primary", "surfaceContainer", "text"),
    ("primary", "surfaceContainerHighest", "text"),
    ("secondary", "surface", "text"),
    ("secondary", "surfaceContainerHighest", "text"),
    ("tertiary", "surface", "text"),
    ("tertiary", "surfaceContainerHighest", "text"),
    ("error", "surface", "text"),
    ("error", "surfaceContainerHighest", "text"),
    # Fixed accent pairs across both Fixed and FixedDim containers
    ("onPrimaryFixed", "primaryFixed", "text"),
    ("onPrimaryFixed", "primaryFixedDim", "text"),
    ("onPrimaryFixedVariant", "primaryFixed", "text"),
    ("onPrimaryFixedVariant", "primaryFixedDim", "text"),
    ("onSecondaryFixed", "secondaryFixed", "text"),
    ("onSecondaryFixed", "secondaryFixedDim", "text"),
    ("onSecondaryFixedVariant", "secondaryFixed", "text"),
    ("onSecondaryFixedVariant", "secondaryFixedDim", "text"),
    ("onTertiaryFixed", "tertiaryFixed", "text"),
    ("onTertiaryFixed", "tertiaryFixedDim", "text"),
    ("onTertiaryFixedVariant", "tertiaryFixed", "text"),
    ("onTertiaryFixedVariant", "tertiaryFixedDim", "text"),
    # Surface text hierarchy across the entire tonal ramp
    ("onSurface", "surface", "text"),
    ("onSurface", "surfaceDim", "text"),
    ("onSurface", "surfaceBright", "text"),
    ("onSurface", "surfaceContainerLowest", "text"),
    ("onSurface", "surfaceContainerLow", "text"),
    ("onSurface", "surfaceContainer", "text"),
    ("onSurface", "surfaceContainerHigh", "text"),
    ("onSurface", "surfaceContainerHighest", "text"),
    ("onSurfaceVariant", "surface", "text"),
    ("onSurfaceVariant", "surfaceDim", "text"),
    ("onSurfaceVariant", "surfaceBright", "text"),
    ("onSurfaceVariant", "surfaceContainer", "text"),
    ("onSurfaceVariant", "surfaceContainerHighest", "text"),
    # Non-text UI boundary contrast across surfaces
    ("outline", "surface", "ui"),
    ("outline", "surfaceContainer", "ui"),
    ("outline", "surfaceContainerHighest", "ui"),
    # Inverse surfaces (snackbars & inverted overlays)
    ("inverseOnSurface", "inverseSurface", "text"),
    ("inversePrimary", "inverseSurface", "text"),
]

CONTRAST_TIER_THRESHOLDS: dict[str, dict[str, float]] = {
    "standard": {"text": 4.5, "ui": 3.0},
    "medium": {"text": 5.5, "ui": 4.5},
    "high": {"text": 7.0, "ui": 7.0},
}


def _cbrt(x: float) -> float:
    """Python 3.10-compatible real cube root (math.cbrt was added in 3.11)."""
    if x == 0.0:
        return 0.0
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def _parse_alpha(raw: str | None) -> float:
    if raw is None:
        return 1.0
    s = raw.strip()
    if s.endswith("%"):
        val = float(s[:-1]) / 100.0
    else:
        val = float(s)
    return max(0.0, min(1.0, val))


def _hsl_to_rgb(h_deg: float, s_pct: float, l_pct: float) -> tuple[int, int, int]:
    h = (h_deg % 360.0) / 360.0
    s = max(0.0, min(1.0, s_pct / 100.0))
    l = max(0.0, min(1.0, l_pct / 100.0))
    if s == 0.0:
        v = round(l * 255)
        return (v, v, v)
    q = l * (1.0 + s) if l < 0.5 else l + s - l * s
    p = 2.0 * l - q

    def hue_to_rgb(t: float) -> float:
        t = t % 1.0
        if t < 1.0 / 6.0:
            return p + (q - p) * 6.0 * t
        if t < 0.5:
            return q
        if t < 2.0 / 3.0:
            return p + (q - p) * (2.0 / 3.0 - t) * 6.0
        return p

    return (
        max(0, min(255, round(hue_to_rgb(h + 1.0 / 3.0) * 255))),
        max(0, min(255, round(hue_to_rgb(h) * 255))),
        max(0, min(255, round(hue_to_rgb(h - 1.0 / 3.0) * 255))),
    )


def parse_color_rgba(value: str) -> tuple[int, int, int, float]:
    """Parse #RGB/#RGBA/#RRGGBB/#RRGGBBAA, 0xAARRGGBB, rgb()/rgba(), hsl()/hsla(), oklch(), or CSS named color."""
    s = value.strip()
    low = s.lower()
    if low in CSS_NAMED_COLORS:
        return CSS_NAMED_COLORS[low]

    if low.startswith("0x"):
        hex_part = s[2:]
        if len(hex_part) == 8 and re.fullmatch(r"[0-9a-fA-F]{8}", hex_part):
            a = int(hex_part[0:2], 16) / 255.0
            return int(hex_part[2:4], 16), int(hex_part[4:6], 16), int(hex_part[6:8], 16), a
        if len(hex_part) == 6 and re.fullmatch(r"[0-9a-fA-F]{6}", hex_part):
            return int(hex_part[0:2], 16), int(hex_part[2:4], 16), int(hex_part[4:6], 16), 1.0
        raise ValueError(f"Unsupported Compose hex literal: {value}")

    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3 and re.fullmatch(r"[0-9a-fA-F]{3}", h):
            return int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), 1.0
        if len(h) == 4 and re.fullmatch(r"[0-9a-fA-F]{4}", h):
            return (
                int(h[0] * 2, 16),
                int(h[1] * 2, 16),
                int(h[2] * 2, 16),
                int(h[3] * 2, 16) / 255.0,
            )
        if len(h) == 6 and re.fullmatch(r"[0-9a-fA-F]{6}", h):
            return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0
        if len(h) == 8 and re.fullmatch(r"[0-9a-fA-F]{8}", h):
            return (
                int(h[0:2], 16),
                int(h[2:4], 16),
                int(h[4:6], 16),
                int(h[6:8], 16) / 255.0,
            )
        raise ValueError(f"Unsupported hex color: {value}")

    m_rgb = re.fullmatch(
        r"rgba?\(\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})(?:\s*[,/]\s*([0-9.]+%?))?\s*\)",
        s,
        re.IGNORECASE,
    )
    if m_rgb:
        r, g, b = int(m_rgb.group(1)), int(m_rgb.group(2)), int(m_rgb.group(3))
        if all(0 <= c <= 255 for c in (r, g, b)):
            return r, g, b, _parse_alpha(m_rgb.group(4))

    m_hsl = re.fullmatch(
        r"hsla?\(\s*(-?[0-9.]+)(?:deg)?\s*[,\s]\s*([0-9.]+)%\s*[,\s]\s*([0-9.]+)%(?:\s*[,/]\s*([0-9.]+%?))?\s*\)",
        s,
        re.IGNORECASE,
    )
    if m_hsl:
        r, g, b = _hsl_to_rgb(float(m_hsl.group(1)), float(m_hsl.group(2)), float(m_hsl.group(3)))
        return r, g, b, _parse_alpha(m_hsl.group(4))

    m_oklch = re.fullmatch(
        r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+(-?[0-9.]+)(?:deg)?(?:\s*/\s*([0-9.]+%?))?\s*\)",
        s,
        re.IGNORECASE,
    )
    if m_oklch:
        L = float(m_oklch.group(1))
        if m_oklch.group(2) == "%":
            L = L / 100.0
        C = float(m_oklch.group(3))
        H = float(m_oklch.group(4)) % 360.0
        r, g, b = _oklch_to_srgb(L, C, H)
        return r, g, b, _parse_alpha(m_oklch.group(5))

    raise ValueError(f"Unsupported color format: {value}")


def parse_color(value: str) -> tuple[int, int, int]:
    """Parse any supported color string into opaque (r, g, b)."""
    r, g, b, _ = parse_color_rgba(value)
    return (r, g, b)


def composite_over(fg_rgba: tuple[int, int, int, float], bg_rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    """Composite a semi-transparent foreground color over an opaque sRGB background (Porter-Duff source-over)."""
    r, g, b, a = fg_rgba
    if a >= 0.9999:
        return (r, g, b)
    inv = 1.0 - a
    return (
        max(0, min(255, round(r * a + bg_rgb[0] * inv))),
        max(0, min(255, round(g * a + bg_rgb[1] * inv))),
        max(0, min(255, round(b * a + bg_rgb[2] * inv))),
    )


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _srgb_channel_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb_channel(c: float) -> float:
    if c <= 0.0031308:
        return 12.92 * c
    return 1.055 * (c ** (1.0 / 2.4)) - 0.055


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r = _srgb_channel_to_linear(rgb[0] / 255.0)
    g = _srgb_channel_to_linear(rgb[1] / 255.0)
    b = _srgb_channel_to_linear(rgb[2] / 255.0)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(
    fg: str | tuple[int, int, int] | tuple[int, int, int, float],
    bg: str | tuple[int, int, int] | tuple[int, int, int, float],
) -> float:
    """Compute exact WCAG 2.2 luminance contrast ratio, alpha-compositing translucent fg over bg."""
    bg_rgba = parse_color_rgba(bg) if isinstance(bg, str) else (bg if len(bg) == 4 else (*bg, 1.0))
    bg_rgb = (bg_rgba[0], bg_rgba[1], bg_rgba[2])
    if bg_rgba[3] < 0.9999:
        # Composite translucent background against white canvas as conservative baseline
        bg_rgb = composite_over(bg_rgba, (255, 255, 255))

    fg_rgba = parse_color_rgba(fg) if isinstance(fg, str) else (fg if len(fg) == 4 else (*fg, 1.0))
    fg_rgb = composite_over(fg_rgba, bg_rgb)

    l1 = relative_luminance(fg_rgb)
    l2 = relative_luminance(bg_rgb)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def evaluate_contrast(fg: str, bg: str) -> dict[str, Any]:
    fg_rgba = parse_color_rgba(fg)
    bg_rgba = parse_color_rgba(bg)
    bg_rgb = (bg_rgba[0], bg_rgba[1], bg_rgba[2])
    if bg_rgba[3] < 0.9999:
        bg_rgb = composite_over(bg_rgba, (255, 255, 255))
    fg_effective = composite_over(fg_rgba, bg_rgb)
    ratio = contrast_ratio(fg_effective, bg_rgb)

    res: dict[str, Any] = {
        "foreground": rgb_to_hex((fg_rgba[0], fg_rgba[1], fg_rgba[2])),
        "background": rgb_to_hex(bg_rgb),
        "ratio": round(ratio, 2),
        "aa_large_and_ui": ratio >= 3.0,
        "aa_normal_text": ratio >= 4.5,
        "aaa_normal_text": ratio >= 7.0,
    }
    if fg_rgba[3] < 0.9999:
        res["alpha"] = round(fg_rgba[3], 3)
        res["foreground_composited"] = rgb_to_hex(fg_effective)
    return res


def _rgb_to_oklch(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    r = _srgb_channel_to_linear(rgb[0] / 255.0)
    g = _srgb_channel_to_linear(rgb[1] / 255.0)
    b = _srgb_channel_to_linear(rgb[2] / 255.0)

    l_ = _cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m_ = _cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s_ = _cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_val = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_

    C = math.hypot(a, b_val)
    H = math.degrees(math.atan2(b_val, a)) % 360.0
    return L, C, H


def _oklch_to_linear_rgb(L: float, C: float, H: float) -> tuple[float, float, float]:
    h_rad = math.radians(H)
    a = C * math.cos(h_rad)
    b = C * math.sin(h_rad)

    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l3 = l_ * l_ * l_
    m3 = m_ * m_ * m_
    s3 = s_ * s_ * s_

    r = +4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
    g = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
    b_out = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3
    return r, g, b_out


def _oklch_to_srgb(L: float, C: float, H: float) -> tuple[int, int, int]:
    """Convert perceptual OKLCH to in-gamut sRGB by preserving L & H while clamping chroma."""
    L = max(0.0, min(1.0, L))
    if L <= 0.0001:
        return (0, 0, 0)
    if L >= 0.9999:
        return (255, 255, 255)

    def in_gamut(chroma: float) -> bool:
        r, g, b = _oklch_to_linear_rgb(L, chroma, H)
        return -1e-4 <= r <= 1.0001 and -1e-4 <= g <= 1.0001 and -1e-4 <= b <= 1.0001

    c_use = max(0.0, C)
    if not in_gamut(c_use):
        lo, hi = 0.0, c_use
        for _ in range(18):
            mid = (lo + hi) * 0.5
            if in_gamut(mid):
                lo = mid
            else:
                hi = mid
        c_use = lo

    r, g, b = _oklch_to_linear_rgb(L, c_use, H)
    return (
        max(0, min(255, round(_linear_to_srgb_channel(max(0.0, min(1.0, r))) * 255))),
        max(0, min(255, round(_linear_to_srgb_channel(max(0.0, min(1.0, g))) * 255))),
        max(0, min(255, round(_linear_to_srgb_channel(max(0.0, min(1.0, b))) * 255))),
    )


def _tone(hue: float, chroma: float, lightness_pct: float) -> str:
    return rgb_to_hex(_oklch_to_srgb(lightness_pct / 100.0, chroma, hue))


def _ensure_contrast(
    fg_hue: float,
    fg_chroma: float,
    fg_tone: float,
    bg_hexes: str | list[str],
    min_ratio: float,
    prefer_lighter: bool,
) -> str:
    """Adjust OKLCH lightness monotonically until deterministic WCAG contrast >= min_ratio against all bg_hexes."""
    bgs = [parse_color(bg_hexes)] if isinstance(bg_hexes, str) else [parse_color(b) for b in bg_hexes]

    def min_bg_contrast(cand_hex: str) -> float:
        return min(contrast_ratio(cand_hex, b) for b in bgs)

    candidate = _tone(fg_hue, fg_chroma, fg_tone)
    if min_bg_contrast(candidate) >= min_ratio:
        return candidate

    step = 1.25 if prefer_lighter else -1.25
    t = fg_tone
    for _ in range(90):
        t = max(0.0, min(100.0, t + step))
        candidate = _tone(fg_hue, fg_chroma, t)
        if min_bg_contrast(candidate) >= min_ratio:
            return candidate
        if t in (0.0, 100.0):
            break

    # Fallback to pure white/black if needed for extreme high-contrast guarantees
    white_r = min(contrast_ratio((255, 255, 255), b) for b in bgs)
    black_r = min(contrast_ratio((0, 0, 0), b) for b in bgs)
    return "#FFFFFF" if white_r >= black_r else "#000000"


def _derive_palette_axes(
    seed_hex: str,
    variant: str,
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> dict[str, tuple[float, float]]:
    """Derive primary, secondary, tertiary, neutral, neutralVariant, and error (hue, chroma) axes."""
    if variant not in SCHEME_VARIANTS:
        raise ValueError(f"variant must be one of {SCHEME_VARIANTS}, got {variant!r}")

    _, seed_c, seed_h = _rgb_to_oklch(parse_color(seed_hex))
    is_achromatic = seed_c < 0.02

    if variant == "monochrome" or (is_achromatic and variant in ("tonal-spot", "neutral", "fidelity")):
        # Preserve pure neutral grayscale — never inject chroma onto floating-point hue noise
        p_h, p_c = 0.0, 0.0
        s_h, s_c = 0.0, 0.0
        t_h, t_c = 0.0, 0.0
        n_h, n_c, nv_c = 0.0, 0.0, 0.0
    else:
        base_h = 280.0 if is_achromatic else seed_h
        base_c = 0.14 if is_achromatic else seed_c

        if variant == "tonal-spot":
            p_h = base_h
            p_c = max(0.10, min(0.20, base_c))
            s_h = (base_h + 15.0) % 360.0
            s_c = max(0.04, min(0.08, p_c * 0.45))
            t_h = (base_h + 60.0) % 360.0
            t_c = max(0.08, min(0.14, p_c * 0.72))
            n_h = base_h
            n_c = min(0.014, p_c * 0.08)
            nv_c = min(0.028, p_c * 0.16)
        elif variant == "expressive":
            p_h = base_h
            p_c = max(0.14, min(0.24, base_c * 1.15))
            s_h = (base_h + 45.0) % 360.0
            s_c = max(0.08, min(0.14, p_c * 0.60))
            t_h = (base_h + 135.0) % 360.0
            t_c = max(0.11, min(0.19, p_c * 0.82))
            n_h = (base_h + 15.0) % 360.0
            n_c = min(0.020, p_c * 0.10)
            nv_c = min(0.036, p_c * 0.18)
        elif variant == "vibrant":
            p_h = base_h
            p_c = max(0.16, min(0.26, base_c * 1.25))
            s_h = (base_h + 18.0) % 360.0
            s_c = max(0.09, min(0.15, p_c * 0.62))
            t_h = (base_h + 36.0) % 360.0
            t_c = max(0.12, min(0.20, p_c * 0.85))
            n_h = base_h
            n_c = min(0.018, p_c * 0.09)
            nv_c = min(0.034, p_c * 0.17)
        elif variant == "neutral":
            p_h = base_h
            p_c = min(0.055, max(0.025, base_c * 0.35))
            s_h = base_h
            s_c = min(0.035, p_c * 0.65)
            t_h = (base_h + 30.0) % 360.0
            t_c = min(0.050, p_c * 0.85)
            n_h = base_h
            n_c = min(0.006, p_c * 0.12)
            nv_c = min(0.012, p_c * 0.24)
        else:  # fidelity
            p_h = base_h
            p_c = min(0.28, base_c)
            s_h = base_h
            s_c = max(0.03, min(0.14, p_c * 0.55))
            t_h = (base_h + 35.0) % 360.0
            t_c = max(0.06, min(0.20, p_c * 0.78))
            n_h = base_h
            n_c = min(0.016, p_c * 0.08)
            nv_c = min(0.030, p_c * 0.15)

    # Optional custom brand role overrides
    if secondary_hex:
        _, oc, oh = _rgb_to_oklch(parse_color(secondary_hex))
        s_h, s_c = (0.0, 0.0) if oc < 0.02 else (oh, min(0.24, oc))
    if tertiary_hex:
        _, oc, oh = _rgb_to_oklch(parse_color(tertiary_hex))
        t_h, t_c = (0.0, 0.0) if oc < 0.02 else (oh, min(0.24, oc))

    if error_hex:
        _, ec, eh = _rgb_to_oklch(parse_color(error_hex))
        e_h, e_c = (27.0, 0.18) if ec < 0.02 else (eh, min(0.24, max(0.12, ec)))
    else:
        e_h, e_c = 27.0, 0.18

    return {
        "primary": (p_h, p_c),
        "secondary": (s_h, s_c),
        "tertiary": (t_h, t_c),
        "neutral": (n_h, n_c),
        "neutralVariant": (n_h, nv_c),
        "error": (e_h, e_c),
    }


def generate_color_scheme(
    seed_hex: str,
    mode: str = "light",
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> dict[str, str]:
    """Generate all 44 official Material Design 3 color roles for light/dark, 6 variants, and 3 contrast tiers."""
    if mode not in ("light", "dark"):
        raise ValueError(f"mode must be 'light' or 'dark', got {mode!r}")
    if contrast not in ("standard", "medium", "high"):
        raise ValueError(f"contrast must be 'standard', 'medium', or 'high', got {contrast!r}")

    axes = _derive_palette_axes(seed_hex, variant, secondary_hex, tertiary_hex, error_hex)
    p_h, p_c = axes["primary"]
    s_h, s_c = axes["secondary"]
    t_h, t_c = axes["tertiary"]
    n_h, n_c = axes["neutral"]
    _, nv_c = axes["neutralVariant"]
    e_h, e_c = axes["error"]

    min_text = {"standard": 4.65, "medium": 5.75, "high": 7.25}[contrast]
    min_ui = {"standard": 3.15, "medium": 4.65, "high": 7.15}[contrast]

    if mode == "light":
        primary_t = {"standard": 46.0, "medium": 38.0, "high": 28.0}[contrast]
        p_cont_t = {"standard": 91.0, "medium": 88.0, "high": 86.0}[contrast]
        sec_t = {"standard": 46.0, "medium": 38.0, "high": 28.0}[contrast]
        s_cont_t = {"standard": 90.0, "medium": 88.0, "high": 86.0}[contrast]
        ter_t = {"standard": 46.0, "medium": 38.0, "high": 28.0}[contrast]
        t_cont_t = {"standard": 91.0, "medium": 88.0, "high": 86.0}[contrast]
        err_t = {"standard": 45.0, "medium": 38.0, "high": 28.0}[contrast]
        e_cont_t = {"standard": 92.0, "medium": 88.0, "high": 86.0}[contrast]

        scheme: dict[str, str] = {
            "surface": _tone(n_h, n_c, 98.5),
            "surfaceDim": _tone(n_h, n_c, 89.5),
            "surfaceBright": _tone(n_h, n_c, 98.5),
            "surfaceContainerLowest": _tone(n_h, n_c, 100.0),
            "surfaceContainerLow": _tone(n_h, n_c, 96.5),
            "surfaceContainer": _tone(n_h, n_c, 94.5),
            "surfaceContainerHigh": _tone(n_h, n_c, 92.5),
            "surfaceContainerHighest": _tone(n_h, n_c, 90.0),
            "primaryContainer": _tone(p_h, p_c * 0.72, p_cont_t),
            "secondaryContainer": _tone(s_h, s_c * 0.85, s_cont_t),
            "tertiaryContainer": _tone(t_h, t_c * 0.72, t_cont_t),
            "errorContainer": _tone(e_h, e_c * 0.65, e_cont_t),
            "inverseSurface": _tone(n_h, n_c, 26.0),
            "scrim": "#000000",
        }
        surface_targets = [scheme["surface"], scheme["surfaceDim"], scheme["surfaceContainerHighest"]]

        # Ensure accent roles are readable as text/icons on all light surfaces
        scheme["primary"] = _ensure_contrast(p_h, p_c, primary_t, surface_targets, min_text, False)
        scheme["secondary"] = _ensure_contrast(s_h, s_c, sec_t, surface_targets, min_text, False)
        scheme["tertiary"] = _ensure_contrast(t_h, t_c, ter_t, surface_targets, min_text, False)
        scheme["error"] = _ensure_contrast(e_h, e_c, err_t, surface_targets, min_text, False)

        # Ensure neutral text & outlines across the entire surface ramp (including surfaceDim & surfaceContainerHighest)
        scheme["onSurface"] = _ensure_contrast(n_h, n_c, 18.0, surface_targets, min_text, False)
        scheme["onSurfaceVariant"] = _ensure_contrast(n_h, nv_c, 38.0, surface_targets, min_text, False)
        scheme["outline"] = _ensure_contrast(n_h, nv_c, 52.0, surface_targets, min_ui, False)
        scheme["outlineVariant"] = _tone(n_h, nv_c, {"standard": 82.0, "medium": 68.0, "high": 50.0}[contrast])

        scheme["onPrimary"] = _ensure_contrast(p_h, p_c * 0.2, 99.0, scheme["primary"], min_text, True)
        scheme["onPrimaryContainer"] = _ensure_contrast(p_h, p_c * 0.6, 20.0, scheme["primaryContainer"], min_text, False)
        scheme["onSecondary"] = _ensure_contrast(s_h, s_c * 0.2, 99.0, scheme["secondary"], min_text, True)
        scheme["onSecondaryContainer"] = _ensure_contrast(s_h, s_c * 0.6, 20.0, scheme["secondaryContainer"], min_text, False)
        scheme["onTertiary"] = _ensure_contrast(t_h, t_c * 0.2, 99.0, scheme["tertiary"], min_text, True)
        scheme["onTertiaryContainer"] = _ensure_contrast(t_h, t_c * 0.6, 20.0, scheme["tertiaryContainer"], min_text, False)
        scheme["onError"] = _ensure_contrast(e_h, e_c * 0.2, 99.0, scheme["error"], min_text, True)
        scheme["onErrorContainer"] = _ensure_contrast(e_h, e_c * 0.6, 20.0, scheme["errorContainer"], min_text, False)

        scheme["inverseOnSurface"] = _ensure_contrast(n_h, n_c, 95.0, scheme["inverseSurface"], min_text, True)
        scheme["inversePrimary"] = _ensure_contrast(p_h, p_c * 0.85, 82.0, scheme["inverseSurface"], min_text, True)
    else:
        primary_t = {"standard": 82.0, "medium": 87.0, "high": 94.0}[contrast]
        p_cont_t = {"standard": 35.0, "medium": 32.0, "high": 26.0}[contrast]
        sec_t = {"standard": 82.0, "medium": 87.0, "high": 94.0}[contrast]
        s_cont_t = {"standard": 35.0, "medium": 32.0, "high": 26.0}[contrast]
        ter_t = {"standard": 82.0, "medium": 87.0, "high": 94.0}[contrast]
        t_cont_t = {"standard": 35.0, "medium": 32.0, "high": 26.0}[contrast]
        err_t = {"standard": 82.0, "medium": 88.0, "high": 94.0}[contrast]
        e_cont_t = {"standard": 34.0, "medium": 32.0, "high": 26.0}[contrast]

        scheme = {
            "surface": _tone(n_h, n_c, 16.0),
            "surfaceDim": _tone(n_h, n_c, 14.0),
            "surfaceBright": _tone(n_h, n_c, 29.0),
            "surfaceContainerLowest": _tone(n_h, n_c, 11.0),
            "surfaceContainerLow": _tone(n_h, n_c, 18.0),
            "surfaceContainer": _tone(n_h, n_c, 20.5),
            "surfaceContainerHigh": _tone(n_h, n_c, 24.0),
            "surfaceContainerHighest": _tone(n_h, n_c, 28.0),
            "primaryContainer": _tone(p_h, p_c * 0.85, p_cont_t),
            "secondaryContainer": _tone(s_h, s_c * 0.9, s_cont_t),
            "tertiaryContainer": _tone(t_h, t_c * 0.85, t_cont_t),
            "errorContainer": _tone(e_h, e_c * 0.85, e_cont_t),
            "inverseSurface": _tone(n_h, n_c, 92.0),
            "scrim": "#000000",
        }
        surface_targets = [scheme["surface"], scheme["surfaceBright"], scheme["surfaceContainerHighest"]]

        scheme["primary"] = _ensure_contrast(p_h, p_c * 0.85, primary_t, surface_targets, min_text, True)
        scheme["secondary"] = _ensure_contrast(s_h, s_c * 0.9, sec_t, surface_targets, min_text, True)
        scheme["tertiary"] = _ensure_contrast(t_h, t_c * 0.85, ter_t, surface_targets, min_text, True)
        scheme["error"] = _ensure_contrast(e_h, e_c * 0.8, err_t, surface_targets, min_text, True)

        scheme["onSurface"] = _ensure_contrast(n_h, n_c, 91.0, surface_targets, min_text, True)
        scheme["onSurfaceVariant"] = _ensure_contrast(n_h, nv_c, 80.0, surface_targets, min_text, True)
        scheme["outline"] = _ensure_contrast(n_h, nv_c, 65.0, surface_targets, min_ui, True)
        scheme["outlineVariant"] = _tone(n_h, nv_c, {"standard": 36.0, "medium": 52.0, "high": 68.0}[contrast])

        scheme["onPrimary"] = _ensure_contrast(p_h, p_c * 0.6, 22.0, scheme["primary"], min_text, False)
        scheme["onPrimaryContainer"] = _ensure_contrast(p_h, p_c * 0.3, 94.0, scheme["primaryContainer"], min_text, True)
        scheme["onSecondary"] = _ensure_contrast(s_h, s_c * 0.6, 22.0, scheme["secondary"], min_text, False)
        scheme["onSecondaryContainer"] = _ensure_contrast(s_h, s_c * 0.3, 94.0, scheme["secondaryContainer"], min_text, True)
        scheme["onTertiary"] = _ensure_contrast(t_h, t_c * 0.6, 22.0, scheme["tertiary"], min_text, False)
        scheme["onTertiaryContainer"] = _ensure_contrast(t_h, t_c * 0.3, 94.0, scheme["tertiaryContainer"], min_text, True)
        scheme["onError"] = _ensure_contrast(e_h, e_c * 0.6, 22.0, scheme["error"], min_text, False)
        scheme["onErrorContainer"] = _ensure_contrast(e_h, e_c * 0.3, 94.0, scheme["errorContainer"], min_text, True)

        scheme["inverseOnSurface"] = _ensure_contrast(n_h, n_c, 22.0, scheme["inverseSurface"], min_text, False)
        scheme["inversePrimary"] = _ensure_contrast(p_h, p_c, 45.0, scheme["inverseSurface"], min_text, False)

    # Fixed Accent roles stay consistent across light & dark polarity
    # Keep fixedDim light enough in High contrast so dark on*FixedVariant easily achieves >= 7.0:1
    pf_t = {"standard": 91.0, "medium": 89.0, "high": 89.0}[contrast]
    pf_dim_t = {"standard": 82.0, "medium": 81.0, "high": 80.0}[contrast]

    scheme["primaryFixed"] = _tone(p_h, p_c * 0.72, pf_t)
    scheme["primaryFixedDim"] = _tone(p_h, p_c * 0.85, pf_dim_t)
    pf_bgs = [scheme["primaryFixed"], scheme["primaryFixedDim"]]
    scheme["onPrimaryFixed"] = _ensure_contrast(p_h, p_c * 0.6, 18.0, pf_bgs, min_text, False)
    scheme["onPrimaryFixedVariant"] = _ensure_contrast(p_h, p_c * 0.6, 30.0, pf_bgs, min_text, False)

    scheme["secondaryFixed"] = _tone(s_h, s_c * 0.85, pf_t)
    scheme["secondaryFixedDim"] = _tone(s_h, s_c * 0.9, pf_dim_t)
    sf_bgs = [scheme["secondaryFixed"], scheme["secondaryFixedDim"]]
    scheme["onSecondaryFixed"] = _ensure_contrast(s_h, s_c * 0.6, 18.0, sf_bgs, min_text, False)
    scheme["onSecondaryFixedVariant"] = _ensure_contrast(s_h, s_c * 0.6, 30.0, sf_bgs, min_text, False)

    scheme["tertiaryFixed"] = _tone(t_h, t_c * 0.72, pf_t)
    scheme["tertiaryFixedDim"] = _tone(t_h, t_c * 0.85, pf_dim_t)
    tf_bgs = [scheme["tertiaryFixed"], scheme["tertiaryFixedDim"]]
    scheme["onTertiaryFixed"] = _ensure_contrast(t_h, t_c * 0.6, 18.0, tf_bgs, min_text, False)
    scheme["onTertiaryFixedVariant"] = _ensure_contrast(t_h, t_c * 0.6, 30.0, tf_bgs, min_text, False)

    return scheme


def verify_scheme_contrast(scheme: dict[str, str], contrast: str = "standard") -> dict[str, Any]:
    """Verify every official role/onRole, accent-on-surface, fixedDim, and outline pair deterministically."""
    if contrast not in CONTRAST_TIER_THRESHOLDS:
        raise ValueError(f"contrast must be 'standard', 'medium', or 'high', got {contrast!r}")

    thresholds = CONTRAST_TIER_THRESHOLDS[contrast]
    failures: list[dict[str, Any]] = []
    checked = 0
    min_ratio_seen = 21.0

    for fg_role, bg_role, kind in ROLE_CONTRAST_PAIRS:
        if fg_role not in scheme or bg_role not in scheme:
            continue
        checked += 1
        target = thresholds[kind]
        ratio = contrast_ratio(scheme[fg_role], scheme[bg_role])
        min_ratio_seen = min(min_ratio_seen, ratio)
        if ratio < target:
            failures.append(
                {
                    "pair": f"{fg_role} on {bg_role}",
                    "fg": scheme[fg_role],
                    "bg": scheme[bg_role],
                    "ratio": round(ratio, 2),
                    "required": round(target, 2),
                }
            )
    return {
        "checked_pairs": checked,
        "min_ratio": round(min_ratio_seen, 2),
        "passed": len(failures) == 0,
        "failures": failures,
    }


def _camel_to_kebab(name: str) -> str:
    return re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name).lower()


def _kebab_to_camel(name: str) -> str:
    parts = name.strip().split("-")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def _emit_css_color_vars(scheme: dict[str, str], indent: str = "  ") -> list[str]:
    return [f"{indent}--md-sys-color-{_camel_to_kebab(role)}: {val};" for role, val in scheme.items()]


def format_css(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    light_high = generate_color_scheme(seed_hex, "light", "high", variant, secondary_hex, tertiary_hex, error_hex)
    dark_high = generate_color_scheme(seed_hex, "dark", "high", variant, secondary_hex, tertiary_hex, error_hex)

    seed_norm = rgb_to_hex(parse_color(seed_hex))
    lines = [
        f"/* Material Design 3 Semantic Tokens (seed: {seed_norm}, variant: {variant}, contrast: {contrast}) */",
        ":root,",
        '[data-theme="light"] {',
        "  color-scheme: light dark;",
        "",
        "  /* Color roles (Light) */",
        *_emit_css_color_vars(light, "  "),
        "",
        "  /* State-layer opacity tokens */",
    ]
    for state, opacity in STATE_LAYERS.items():
        lines.append(f"  --md-sys-state-{_camel_to_kebab(state)}-opacity: {opacity};")

    lines.extend(["", "  /* Named shape corner scale */"])
    for shape, radius in SHAPE_SCALE.items():
        lines.append(f"  --md-sys-shape-corner-{shape}: {radius};")

    lines.extend(["", "  /* Motion spring parameters (M3 Expressive spatial vs critically damped effects) */"])
    for scheme_name, springs in MOTION_SPRINGS.items():
        for spring_name, params in springs.items():
            lines.append(f"  --md-sys-motion-{scheme_name}-{spring_name}-damping: {params['damping']};")
            lines.append(f"  --md-sys-motion-{scheme_name}-{spring_name}-stiffness: {params['stiffness']};")

    lines.extend(["", "  /* Typography scale (30 styles: 15 Baseline + 15 Emphasized) */"])
    for style_variant, styles in TYPOGRAPHY_SCALE.items():
        prefix = "" if style_variant == "baseline" else "-emphasized"
        for role_name, spec in styles.items():
            lines.append(f"  --md-sys-typescale-{role_name}{prefix}-size: {spec['size']};")
            lines.append(f"  --md-sys-typescale-{role_name}{prefix}-line-height: {spec['lineHeight']};")
            lines.append(f"  --md-sys-typescale-{role_name}{prefix}-weight: {spec['weight']};")
            lines.append(f"  --md-sys-typescale-{role_name}{prefix}-tracking: {spec['tracking']};")

    lines.append("}")

    # OS Dark Mode (overridable by explicit [data-theme="light"])
    lines.extend(["", "@media (prefers-color-scheme: dark) {", "  :root:not([data-theme=\"light\"]) {"])
    lines.extend(_emit_css_color_vars(dark, "    "))
    lines.extend(["  }", "}"])

    # Explicit Dark Mode attribute
    lines.extend(["", '[data-theme="dark"] {', "  color-scheme: dark;"])
    lines.extend(_emit_css_color_vars(dark, "  "))
    lines.append("}")

    # Explicit Light Mode attribute (overrides OS dark preference cleanly)
    lines.extend(["", '[data-theme="light"] {', "  color-scheme: light;"])
    lines.extend(_emit_css_color_vars(light, "  "))
    lines.append("}")

    # High Contrast (preserves OS dark polarity AND explicit data-theme polarity)
    lines.extend(["", "@media (prefers-contrast: more) {", "  :root,", '  [data-theme="light"] {'])
    lines.extend(_emit_css_color_vars(light_high, "    "))
    lines.extend(["  }", '  [data-theme="dark"] {'])
    lines.extend(_emit_css_color_vars(dark_high, "    "))
    lines.extend(["  }", "}"])

    lines.extend(
        [
            "",
            "@media (prefers-color-scheme: dark) and (prefers-contrast: more) {",
            '  :root:not([data-theme="light"]) {',
            *_emit_css_color_vars(dark_high, "    "),
            "  }",
            "}",
            "",
            "@media (prefers-reduced-motion: reduce) {",
            "  :root {",
            "    --md-sys-motion-reduced: 1;",
            "  }",
            "  *, *::before, *::after {",
            "    animation-duration: 0.01ms !important;",
            "    animation-iteration-count: 1 !important;",
            "    transition-duration: 0.01ms !important;",
            "    scroll-behavior: auto !important;",
            "  }",
            "}",
            "",
        ]
    )
    return "\n".join(lines)


def _rem_to_sp(rem_str: str) -> str:
    val = float(rem_str.replace("rem", "")) * 16.0
    return f"{val:g}.sp"


def format_compose(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    light_med = generate_color_scheme(seed_hex, "light", "medium", variant, secondary_hex, tertiary_hex, error_hex)
    dark_med = generate_color_scheme(seed_hex, "dark", "medium", variant, secondary_hex, tertiary_hex, error_hex)
    light_hi = generate_color_scheme(seed_hex, "light", "high", variant, secondary_hex, tertiary_hex, error_hex)
    dark_hi = generate_color_scheme(seed_hex, "dark", "high", variant, secondary_hex, tertiary_hex, error_hex)

    def emit_scheme(fn_name: str, var_name: str, data: dict[str, str]) -> list[str]:
        # Include background/onBackground/surfaceVariant/surfaceTint explicitly so Compose never falls back to default M3 purple
        ordered = dict(data)
        ordered["background"] = data["surface"]
        ordered["onBackground"] = data["onSurface"]
        ordered["surfaceVariant"] = data["surfaceContainerHighest"]
        ordered["surfaceTint"] = data["primary"]
        out = [f"val {var_name} = {fn_name}("]
        for role, val in ordered.items():
            out.append(f"    {role} = Color(0xFF{val[1:]}),")
        out.append(")")
        return out

    base_type = TYPOGRAPHY_SCALE["baseline"]
    seed_norm = rgb_to_hex(parse_color(seed_hex))

    lines = [
        f"// Material Design 3 Theme Tokens (seed: {seed_norm}, variant: {variant}, contrast: {contrast})",
        "// Target: androidx.compose.material3 (Compose Material 3 1.5+ with stable MotionScheme & Fixed color roles)",
        "import androidx.compose.foundation.shape.RoundedCornerShape",
        "import androidx.compose.material3.MotionScheme",
        "import androidx.compose.material3.Shapes",
        "import androidx.compose.material3.Typography",
        "import androidx.compose.material3.darkColorScheme",
        "import androidx.compose.material3.lightColorScheme",
        "import androidx.compose.ui.graphics.Color",
        "import androidx.compose.ui.text.TextStyle",
        "import androidx.compose.ui.text.font.FontWeight",
        "import androidx.compose.ui.unit.dp",
        "import androidx.compose.ui.unit.sp",
        "",
        *emit_scheme("lightColorScheme", "AppLightColorScheme", light),
        "",
        *emit_scheme("darkColorScheme", "AppDarkColorScheme", dark),
        "",
        *emit_scheme("lightColorScheme", "AppLightMediumContrastColorScheme", light_med),
        "",
        *emit_scheme("darkColorScheme", "AppDarkMediumContrastColorScheme", dark_med),
        "",
        *emit_scheme("lightColorScheme", "AppLightHighContrastColorScheme", light_hi),
        "",
        *emit_scheme("darkColorScheme", "AppDarkHighContrastColorScheme", dark_hi),
        "",
        "val AppShapes = Shapes(",
        "    extraSmall = RoundedCornerShape(4.dp),",
        "    small = RoundedCornerShape(8.dp),",
        "    medium = RoundedCornerShape(12.dp),",
        "    large = RoundedCornerShape(16.dp),",
        "    extraLarge = RoundedCornerShape(28.dp),",
        ")",
        "",
        "// 15 Baseline typography roles (apply FontWeight.Medium / SemiBold selectively for the 15 Emphasized roles)",
        "val AppTypography = Typography(",
    ]
    for role_kebab, spec in base_type.items():
        role_camel = _kebab_to_camel(role_kebab)
        w = int(spec["weight"])
        fw = {400: "FontWeight.Normal", 500: "FontWeight.Medium", 600: "FontWeight.SemiBold"}.get(w, "FontWeight.Normal")
        lines.append(
            f"    {role_camel} = TextStyle(fontSize = {_rem_to_sp(str(spec['size']))}, "
            f"lineHeight = {_rem_to_sp(str(spec['lineHeight']))}, "
            f"letterSpacing = {_rem_to_sp(str(spec['tracking']))}, fontWeight = {fw}),"
        )
    lines.extend(
        [
            ")",
            "",
            "// Choose MotionScheme.expressive() for focal expressive surfaces",
            "// or MotionScheme.standard() for calm productivity workflows.",
            f"val AppMotionScheme = MotionScheme.{'expressive' if variant == 'expressive' else 'standard'}()",
            "",
        ]
    )
    return "\n".join(lines)


def format_tailwind(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    """Emit Tailwind CSS v4 @theme bindings layered cleanly over M3 --md-sys-* semantic CSS tokens."""
    base_css = format_css(seed_hex, contrast, variant, secondary_hex, tertiary_hex, error_hex)
    sample = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)

    tw_lines = [
        "/* Tailwind CSS v4 @theme semantic bridge to Material Design 3 tokens */",
        "@theme inline {",
    ]
    for role in sample:
        kebab = _camel_to_kebab(role)
        tw_lines.append(f"  --color-{kebab}: var(--md-sys-color-{kebab});")
    tw_lines.append("")
    for shape in SHAPE_SCALE:
        tw_lines.append(f"  --radius-md-{shape}: var(--md-sys-shape-corner-{shape});")
    tw_lines.extend(["}", ""])
    return base_css + "\n" + "\n".join(tw_lines)


def format_dtcg(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    """Emit W3C Design Tokens Community Group (DTCG) format (.tokens.json)."""
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    light_hi = generate_color_scheme(seed_hex, "light", "high", variant, secondary_hex, tertiary_hex, error_hex)
    dark_hi = generate_color_scheme(seed_hex, "dark", "high", variant, secondary_hex, tertiary_hex, error_hex)

    def wrap_colors(scheme: dict[str, str]) -> dict[str, dict[str, str]]:
        return {k: {"$type": "color", "$value": v} for k, v in scheme.items()}

    doc: dict[str, Any] = {
        "$description": (
            f"Material Design 3 Semantic Tokens (seed={rgb_to_hex(parse_color(seed_hex))}, "
            f"variant={variant}, contrast={contrast}; OKLCH perceptual derivation)"
        ),
        "color": {
            "light": wrap_colors(light),
            "dark": wrap_colors(dark),
            "lightHighContrast": wrap_colors(light_hi),
            "darkHighContrast": wrap_colors(dark_hi),
        },
        "stateLayer": {
            k: {"$type": "number", "$value": v} for k, v in STATE_LAYERS.items()
        },
        "shape": {
            "corner": {
                k: {"$type": "dimension", "$value": v} for k, v in SHAPE_SCALE.items()
            }
        },
        "motion": {
            scheme_name: {
                spring_name: {
                    "damping": {"$type": "number", "$value": params["damping"]},
                    "stiffness": {"$type": "number", "$value": params["stiffness"]},
                }
                for spring_name, params in springs.items()
            }
            for scheme_name, springs in MOTION_SPRINGS.items()
        },
        "typography": {
            style_variant: {
                role: {
                    "$type": "typography",
                    "$value": {
                        "fontSize": spec["size"],
                        "lineHeight": spec["lineHeight"],
                        "fontWeight": spec["weight"],
                        "letterSpacing": spec["tracking"],
                    },
                }
                for role, spec in styles.items()
            }
            for style_variant, styles in TYPOGRAPHY_SCALE.items()
        },
    }
    return json.dumps(doc, indent=2) + "\n"


def format_angular(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    """Emit Angular Material M3 SCSS bridging --mat-sys-* and --md-sys-* semantic variables."""
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    seed_norm = rgb_to_hex(parse_color(seed_hex))

    lines = [
        f"// Angular Material 3 Theme Tokens (seed: {seed_norm}, variant: {variant}, contrast: {contrast})",
        "// Target: @angular/material (M3 system variables --mat-sys-* + --md-sys-*)",
        "@use '@angular/material' as mat;",
        "",
        "html {",
        "  color-scheme: light dark;",
        "  @include mat.theme((",
        "    color: mat.$violet-palette,",
        "    typography: Roboto,",
        "    density: 0,",
        "  ));",
        "",
        "  // Override Angular Material system variables with brand semantic roles (Light)",
    ]
    for role, val in light.items():
        kebab = _camel_to_kebab(role)
        lines.append(f"  --mat-sys-{kebab}: {val};")
        lines.append(f"  --md-sys-color-{kebab}: var(--mat-sys-{kebab});")

    lines.extend(["}", "", "@media (prefers-color-scheme: dark) {", '  html:not([data-theme="light"]) {'])
    for role, val in dark.items():
        kebab = _camel_to_kebab(role)
        lines.append(f"    --mat-sys-{kebab}: {val};")
    lines.extend(["  }", "}", "", 'html[data-theme="dark"] {', "  color-scheme: dark;"])
    for role, val in dark.items():
        kebab = _camel_to_kebab(role)
        lines.append(f"  --mat-sys-{kebab}: {val};")
    lines.extend(["}", ""])
    return "\n".join(lines)


def format_flutter(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> str:
    """Emit Flutter Material 3 Dart ColorScheme and ThemeData definitions."""
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    light_hi = generate_color_scheme(seed_hex, "light", "high", variant, secondary_hex, tertiary_hex, error_hex)
    dark_hi = generate_color_scheme(seed_hex, "dark", "high", variant, secondary_hex, tertiary_hex, error_hex)
    seed_norm = rgb_to_hex(parse_color(seed_hex))

    def emit_dart_scheme(name: str, brightness: str, data: dict[str, str]) -> list[str]:
        out = [f"const ColorScheme {name} = ColorScheme(", f"  brightness: Brightness.{brightness},"]
        for role, val in data.items():
            out.append(f"  {role}: Color(0xFF{val[1:]}),")
        out.append(");")
        return out

    lines = [
        f"// Material Design 3 Flutter Theme Tokens (seed: {seed_norm}, variant: {variant}, contrast: {contrast})",
        "import 'package:flutter/material.dart';",
        "",
        *emit_dart_scheme("appLightColorScheme", "light", light),
        "",
        *emit_dart_scheme("appDarkColorScheme", "dark", dark),
        "",
        *emit_dart_scheme("appLightHighContrastColorScheme", "light", light_hi),
        "",
        *emit_dart_scheme("appDarkHighContrastColorScheme", "dark", dark_hi),
        "",
        "ThemeData buildAppTheme(ColorScheme colorScheme) => ThemeData(",
        "  useMaterial3: true,",
        "  colorScheme: colorScheme,",
        ");",
        "",
    ]
    return "\n".join(lines)


def build_token_bundle(
    seed_hex: str,
    contrast: str = "standard",
    variant: str = "tonal-spot",
    secondary_hex: str | None = None,
    tertiary_hex: str | None = None,
    error_hex: str | None = None,
) -> dict[str, Any]:
    light = generate_color_scheme(seed_hex, "light", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    dark = generate_color_scheme(seed_hex, "dark", contrast, variant, secondary_hex, tertiary_hex, error_hex)
    return {
        "seed": rgb_to_hex(parse_color(seed_hex)),
        "variant": variant,
        "contrast": contrast,
        "colorEngine": "oklch-perceptual-approx (WCAG 2.2 contrast-guaranteed; zero external deps)",
        "schemes": {"light": light, "dark": dark},
        "contrastVerification": {
            "light": verify_scheme_contrast(light, contrast),
            "dark": verify_scheme_contrast(dark, contrast),
        },
        "stateLayers": STATE_LAYERS,
        "shapeScale": SHAPE_SCALE,
        "motionSprings": MOTION_SPRINGS,
        "typography": TYPOGRAPHY_SCALE,
    }


def strip_css_comments(css_text: str) -> str:
    """Replace /* ... */ CSS comments with spaces while preserving every newline for exact line reporting."""
    return re.sub(
        r"/\*.*?\*/",
        lambda m: "".join("\n" if ch == "\n" else " " for ch in m.group(0)),
        css_text,
        flags=re.S,
    )


def _iter_css_rule_blocks(clean_css: str) -> list[tuple[str, str, int]]:
    """Extract leaf CSS selector blocks with outer @media/@supports context and exact starting line number."""
    blocks: list[tuple[str, str, int]] = []
    n = len(clean_css)

    def parse_range(start: int, end: int, prefix: str) -> None:
        i = start
        while i < end:
            # Skip whitespace and stray semicolons
            while i < end and clean_css[i] in " \t\r\n;":
                i += 1
            if i >= end:
                break
            header_start = i
            # Advance to next '{' or ';'
            while i < end and clean_css[i] not in "{;":
                i += 1
            if i >= end or clean_css[i] == ";":
                i += 1
                continue
            header = " ".join(clean_css[header_start:i].split())
            body_start = i + 1
            depth = 1
            j = body_start
            while j < end and depth > 0:
                if clean_css[j] == "{":
                    depth += 1
                elif clean_css[j] == "}":
                    depth -= 1
                j += 1
            body_end = j - 1
            body = clean_css[body_start:body_end]
            full_selector = f"{prefix} > {header}" if prefix else header
            if header.startswith("@media") or header.startswith("@supports") or header.startswith("@layer"):
                parse_range(body_start, body_end, full_selector)
            else:
                line_no = clean_css.count("\n", 0, header_start) + 1
                blocks.append((full_selector, body, line_no))
            i = j

    parse_range(0, n, "")
    return blocks


def _resolve_var_value(raw_val: str, scope_vars: dict[str, str], global_vars: dict[str, str]) -> str:
    """Resolve CSS var(--name[, fallback]) indirection recursively (up to depth 6)."""
    val = raw_val.strip()
    for _ in range(6):
        m = re.fullmatch(r"var\(\s*(--[a-zA-Z0-9_-]+)(?:\s*,\s*([^)]+))?\s*\)", val)
        if not m:
            break
        var_name = m.group(1).lower()
        fallback = m.group(2).strip() if m.group(2) else None
        if var_name in scope_vars:
            val = scope_vars[var_name]
        elif var_name in global_vars:
            val = global_vars[var_name]
        elif fallback is not None:
            val = fallback
        else:
            break
    return val


def audit_css_tokens(css_text: str) -> list[dict[str, Any]]:
    """Extract --md-sys-color-* scopes from CSS (resolving var(--md-ref-*) & @media context) and check WCAG 2.2 contrast."""
    clean_css = strip_css_comments(css_text)
    blocks = _iter_css_rule_blocks(clean_css)

    # First pass: collect global custom properties (e.g. --md-ref-palette-*) for var() resolution
    global_vars: dict[str, str] = {}
    var_decl_re = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);")
    for selector, body, _ in blocks:
        if ":root" in selector or "html" in selector or not selector.startswith("@media"):
            for vm in var_decl_re.finditer(body):
                name = vm.group(1).lower()
                if name not in global_vars:
                    global_vars[name] = vm.group(2).strip()

    findings: list[dict[str, Any]] = []
    for selector, body, block_line in blocks:
        if "--md-sys-color-" not in body and "--mat-sys-" not in body:
            continue

        scope_vars: dict[str, str] = {}
        role_lines: dict[str, int] = {}
        for vm in var_decl_re.finditer(body):
            name = vm.group(1).lower()
            scope_vars[name] = vm.group(2).strip()

        tokens_raw: dict[str, str] = {}
        for vm in re.finditer(r"--(?:md-sys-color|mat-sys)-([a-z0-9-]+)\s*:\s*([^;]+);", body, re.IGNORECASE):
            role = _kebab_to_camel(vm.group(1).lower())
            resolved = _resolve_var_value(vm.group(2), scope_vars, global_vars)
            try:
                parse_color_rgba(resolved)
                tokens_raw[role] = resolved
                role_lines[role] = block_line + body.count("\n", 0, vm.start())
            except ValueError:
                continue

        if not tokens_raw:
            continue

        # Only evaluate standard baseline thresholds unless selector explicitly targets prefers-contrast: more
        tier = "high" if "prefers-contrast: more" in selector.lower() else "standard"
        thresholds = CONTRAST_TIER_THRESHOLDS[tier]

        for fg_role, bg_role, kind in ROLE_CONTRAST_PAIRS:
            if fg_role in tokens_raw and bg_role in tokens_raw:
                min_ratio = thresholds[kind]
                ratio = contrast_ratio(tokens_raw[fg_role], tokens_raw[bg_role])
                if ratio < min_ratio:
                    ev = evaluate_contrast(tokens_raw[fg_role], tokens_raw[bg_role])
                    findings.append(
                        {
                            "selector": selector,
                            "line": role_lines.get(fg_role, block_line),
                            "pair": f"{fg_role} on {bg_role}",
                            "fg": ev.get("foreground_composited", ev["foreground"]),
                            "bg": ev["background"],
                            "ratio": round(ratio, 2),
                            "required": min_ratio,
                        }
                    )
    return findings


if __name__ == "__main__":
    print(json.dumps(build_token_bundle("#6750A4"), indent=2))
