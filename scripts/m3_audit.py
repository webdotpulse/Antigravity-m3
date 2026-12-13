#!/usr/bin/env python3
"""Zero-dependency static Material Design 3 auditor for Jetpack Compose, Wear OS, Web, Angular Material, and Flutter."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import fnmatch
import json
from pathlib import Path
import re
from typing import Any

from m3_tokens import audit_css_tokens, strip_css_comments

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "build",
    "dist",
    "out",
    ".gradle",
    ".idea",
    ".venv",
    "venv",
    "__pycache__",
    "deliverables",
    "target",
    ".next",
    ".nuxt",
    ".dart_tool",
}

COMPOSE_EXTS = {".kt", ".kts"}
WEB_STYLE_EXTS = {".css", ".scss"}
WEB_MARKUP_EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".ts", ".js"}
FLUTTER_EXTS = {".dart"}
MANIFEST_NAMES = {"package.json", "build.gradle", "build.gradle.kts", "libs.versions.toml", "pubspec.yaml"}
TOKEN_FILE_RE = re.compile(r"(theme|color|palette|token|shape|type|typography)", re.IGNORECASE)

RULE_METADATA: dict[str, dict[str, str]] = {
    "M3-DEP-COMPOSE-M2": {"short": "Deprecated Compose Material 2 dependency", "severity": "BLOCKER"},
    "M3-DEP-WEAR-M2": {"short": "Legacy Wear Compose Material 2 dependency", "severity": "BLOCKER"},
    "M3-DEP-MDC-LEGACY": {"short": "Archived material-components-web dependency", "severity": "BLOCKER"},
    "M3-COMPOSE-M2-IMPORT": {"short": "Deprecated Compose Material 2 import", "severity": "BLOCKER"},
    "M3-WEAR-M2-IMPORT": {"short": "Legacy Wear Compose Material 2 import", "severity": "BLOCKER"},
    "M3-COMPOSE-RAW-COLOR": {"short": "Raw Color(0x...) literal outside theme files", "severity": "WARN"},
    "M3-COMPOSE-RAW-RADIUS": {"short": "Hardcoded RoundedCornerShape radius", "severity": "INFO"},
    "M3-COMPOSE-RAW-FONTSIZE": {"short": "Hardcoded fontSize outside typography files", "severity": "INFO"},
    "M3-COMPOSE-ICON-A11Y": {"short": "Icon-only Compose control missing contentDescription", "severity": "BLOCKER"},
    "M3-COMPOSE-COMPETING-FAB": {"short": "Multiple FABs inside the same composable", "severity": "WARN"},
    "M3-COMPOSE-EXTENDED-FAB-PAIRING": {"short": "Illegal Extended FAB pairing with FAB menu or Floating toolbar", "severity": "BLOCKER"},
    "M3-COMPOSE-NESTED-CARD": {"short": "Nested Card inside another Card", "severity": "WARN"},
    "M3-COMPOSE-LEGACY-SEGMENTED": {"short": "Legacy SegmentedButtonRow (prefer Connected ButtonGroup)", "severity": "INFO"},
    "M3-COMPOSE-SMALL-TOUCH-TARGET": {"short": "Clickable Compose target smaller than 48dp", "severity": "BLOCKER"},
    "M3-COMPOSE-FIXED-TEXT-HEIGHT": {"short": "Fixed Modifier.height on Text (clips at 200% font scaling)", "severity": "WARN"},
    "M3-COMPOSE-NAVBAR-OVERFLOW": {"short": "NavigationBar has more than 5 destinations", "severity": "WARN"},
    "M3-COMPOSE-BOUNCY-EFFECTS-SPRING": {"short": "Effects animation (color/alpha) configured with overshooting spring", "severity": "WARN"},
    "M3-WEB-TOKEN-CONTRAST": {"short": "M3 semantic CSS color token pair fails WCAG 2.2 contrast", "severity": "BLOCKER"},
    "M3-WEB-MISSING-DARK": {"short": "M3 CSS tokens missing dark theme parity", "severity": "WARN"},
    "M3-WEB-MISSING-REDUCED-MOTION": {"short": "Animations alongside M3 tokens missing prefers-reduced-motion", "severity": "WARN"},
    "M3-WEB-MDC-LEGACY": {"short": "Archived material-components-web / @material/mdc reference", "severity": "BLOCKER"},
    "M3-WEB-ICON-A11Y": {"short": "Icon-only Web/Angular M3 button missing accessible name", "severity": "BLOCKER"},
    "M3-ANGULAR-LEGACY-M2": {"short": "Deprecated Angular Material M2/legacy API or class", "severity": "BLOCKER"},
    "M3-WEB-OUTLINE-NONE": {"short": "Focus outline suppressed without :focus-visible replacement", "severity": "WARN"},
    "M3-WEB-ZOOM-DISABLED": {"short": "Viewport meta disables user pinch-to-zoom", "severity": "BLOCKER"},
    "M3-FLUTTER-M2-OPT-OUT": {"short": "Flutter ThemeData explicitly opts out of Material 3", "severity": "BLOCKER"},
    "M3-FLUTTER-M2-WIDGET": {"short": "Deprecated Flutter Material 2 button widget", "severity": "WARN"},
}


@dataclass
class Finding:
    rule: str
    severity: str  # BLOCKER | WARN | INFO
    file: str
    line: int
    message: str
    remediation: str


def _load_ignore_patterns(root: Path) -> list[str]:
    ignore_file = (root if root.is_dir() else root.parent) / ".m3auditignore"
    if not ignore_file.is_file():
        return []
    patterns: list[str] = []
    for raw in ignore_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        patterns.append(line)
    return patterns


def _is_ignored(rel: str, patterns: list[str]) -> bool:
    if not patterns:
        return False
    parts = Path(rel).parts
    for pat in patterns:
        clean = pat.rstrip("/")
        if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(rel, clean):
            return True
        if any(fnmatch.fnmatch(part, clean) for part in parts):
            return True
    return False


def _iter_files(root: Path, ignore_patterns: list[str]) -> list[Path]:
    if root.is_file():
        return [root]
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        rel_path = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel_path.parts):
            continue
        if _is_ignored(rel_path.as_posix(), ignore_patterns):
            continue
        files.append(path)
    return files


def _line_number(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _mask_c_style_comments(text: str) -> str:
    """Mask // and /* ... */ comments with spaces (preserving newlines and string literals)."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str: str | None = None
    while i < n:
        ch = text[i]
        if in_str is not None:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue

        if ch in ('"', "'", "`"):
            in_str = ch
            out.append(ch)
            i += 1
            continue

        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue

        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            out.append(" ")
            out.append(" ")
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    out.append(" ")
                    out.append(" ")
                    i += 2
                    break
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            continue

        out.append(ch)
        i += 1
    return "".join(out)


def _mask_html_comments(text: str) -> str:
    return re.sub(
        r"<!--.*?-->",
        lambda m: "".join("\n" if ch == "\n" else " " for ch in m.group(0)),
        text,
        flags=re.S,
    )


def _find_matching_delim(text: str, open_pos: int, open_ch: str, close_ch: str) -> int:
    """Find matching closing delimiter from open_pos, respecting nested pairs and string literals."""
    n = len(text)
    if open_pos >= n or text[open_pos] != open_ch:
        return -1
    depth = 0
    i = open_pos
    in_str: str | None = None
    while i < n:
        ch = text[i]
        if in_str is not None:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ('"', "'"):
            in_str = ch
            i += 1
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def _extract_call_and_lambda(text: str, paren_or_brace_pos: int) -> tuple[str, str, int]:
    """Extract (args_inside_parens, trailing_lambda_body, end_pos) from a Kotlin/Compose call."""
    n = len(text)
    i = paren_or_brace_pos
    while i < n and text[i] in " \t\r\n":
        i += 1
    args_text = ""
    if i < n and text[i] == "(":
        close_p = _find_matching_delim(text, i, "(", ")")
        if close_p == -1:
            return "", "", i
        args_text = text[i + 1 : close_p]
        i = close_p + 1

    j = i
    while j < n and text[j] in " \t\r\n":
        j += 1
    lambda_text = ""
    if j < n and text[j] == "{":
        close_b = _find_matching_delim(text, j, "{", "}")
        if close_b != -1:
            lambda_text = text[j + 1 : close_b]
            return args_text, lambda_text, close_b + 1
    return args_text, lambda_text, i


def _iter_kotlin_function_scopes(clean_text: str) -> list[tuple[int, str]]:
    """Extract (body_start_offset, body_text) for Kotlin functions so screen-level rules don't bleed across previews."""
    scopes: list[tuple[int, str]] = []
    for m in re.finditer(r"\bfun\s+(?:<[^>]+>\s*)?[A-Za-z0-9_.]+\s*\(", clean_text):
        paren_pos = m.end() - 1
        close_p = _find_matching_delim(clean_text, paren_pos, "(", ")")
        if close_p == -1:
            continue
        # Advance past optional return type until '{' or '=' or newline-fun
        k = close_p + 1
        n = len(clean_text)
        while k < n and clean_text[k] not in "{=":
            k += 1
        if k < n and clean_text[k] == "{":
            close_b = _find_matching_delim(clean_text, k, "{", "}")
            if close_b != -1:
                scopes.append((k + 1, clean_text[k + 1 : close_b]))
    if not scopes:
        scopes.append((0, clean_text))
    return scopes


def _parse_suppressions(raw_text: str) -> dict[int, set[str] | None]:
    """Parse inline `m3-audit-ignore[: RULE1, RULE2]` comments. Value None means suppress all rules."""
    suppressed: dict[int, set[str] | None] = {}
    lines = raw_text.splitlines()
    for idx, line in enumerate(lines, start=1):
        m = re.search(r"m3-audit-ignore(?:\s*:\s*([A-Z0-9_,\s-]+))?", line)
        if not m:
            continue
        rules_str = m.group(1)
        rule_set: set[str] | None
        if rules_str and rules_str.strip():
            rule_set = {r.strip() for r in re.split(r"[,\s]+", rules_str.strip()) if r.strip()}
        else:
            rule_set = None

        # Determine if comment stands alone on its line (applies to next line) or is trailing (applies to current line)
        before_comment = line[: m.start()].strip()
        is_comment_only = before_comment in ("//", "/*", "<!--", "#", "")
        target_lines = [idx + 1] if is_comment_only else [idx]
        for tl in target_lines:
            if rule_set is None:
                suppressed[tl] = None
            elif tl not in suppressed:
                suppressed[tl] = set(rule_set)
            elif suppressed[tl] is not None:
                suppressed[tl].update(rule_set)
    return suppressed


def _filter_suppressed(findings: list[Finding], raw_text: str) -> list[Finding]:
    suppressed = _parse_suppressions(raw_text)
    if not suppressed:
        return findings
    kept: list[Finding] = []
    for f in findings:
        if f.line in suppressed:
            rules = suppressed[f.line]
            if rules is None or f.rule in rules:
                continue
        kept.append(f)
    return kept


def _audit_manifest_file(path: Path, rel: str, text: str, stack: set[str], findings: list[Finding]) -> None:
    name = path.name.lower()
    if name == "package.json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return
        deps: dict[str, Any] = {}
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            if isinstance(data.get(key), dict):
                deps.update(data[key])
        if "@angular/material" in deps:
            stack.add("angular-material")
        if "@material/web" in deps:
            stack.add("material-web")
        for dep_name in deps:
            if dep_name == "material-components-web" or dep_name.startswith("@material/mdc-"):
                stack.add("mdc-legacy")
                pos = text.find(dep_name)
                findings.append(
                    Finding(
                        rule="M3-DEP-MDC-LEGACY",
                        severity="BLOCKER",
                        file=rel,
                        line=_line_number(text, pos) if pos >= 0 else 1,
                        message=f"Archived legacy Material Components Web package in package.json: '{dep_name}'.",
                        remediation="Migrate away from archived MDC-Web to Angular Material M3 or semantic --md-sys-* CSS tokens.",
                    )
                )
    elif name in ("build.gradle", "build.gradle.kts", "libs.versions.toml"):
        clean = _mask_c_style_comments(text)
        if "material3" in clean:
            stack.add("compose-m3")
        if "material3-adaptive" in clean or "material3.adaptive" in clean:
            stack.add("compose-adaptive")
        if "wear.compose" in clean:
            stack.add("wear-compose")
        for m in re.finditer(r"androidx\.compose\.material:material(?!-icons\b)(?!3\b)[\w-]*", clean):
            stack.add("compose-m2-legacy")
            findings.append(
                Finding(
                    rule="M3-DEP-COMPOSE-M2",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(text, m.start()),
                    message=f"Deprecated Compose Material 2 artifact detected: '{m.group(0)}'.",
                    remediation="Migrate dependency to androidx.compose.material3:material3 (Compose M3 1.5+).",
                )
            )
        for m in re.finditer(r"androidx\.wear\.compose:compose-material(?!3\b)\b", clean):
            stack.add("wear-m2-legacy")
            findings.append(
                Finding(
                    rule="M3-DEP-WEAR-M2",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(text, m.start()),
                    message=f"Legacy Wear Compose Material 2 artifact detected: '{m.group(0)}'.",
                    remediation="Migrate Wear OS dependency to androidx.wear.compose:compose-material3.",
                )
            )
    elif name == "pubspec.yaml":
        if re.search(r"^\s*flutter\s*:", text, re.MULTILINE):
            stack.add("flutter")


def _audit_compose_file(path: Path, rel: str, raw_text: str, stack: set[str], findings: list[Finding]) -> None:
    clean = _mask_c_style_comments(raw_text)
    file_findings: list[Finding] = []

    if "androidx.compose.material3" in clean:
        stack.add("compose-m3")
    if "androidx.compose.material3.adaptive" in clean:
        stack.add("compose-adaptive")
    if "androidx.wear.compose.material3" in clean:
        stack.add("wear-m3")

    # 1. Deprecated Compose Material 2 imports (explicitly allow androidx.compose.material.icons)
    for m in re.finditer(r"(?m)^\s*import\s+(androidx\.compose\.material\.(?!icons\b)\S+)", clean):
        stack.add("compose-m2-legacy")
        file_findings.append(
            Finding(
                rule="M3-COMPOSE-M2-IMPORT",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Deprecated Compose Material 2 import detected: {m.group(1)}",
                remediation="Migrate to androidx.compose.material3.* (Compose Material 2 is deprecated/unmaintained).",
            )
        )

    # 2. Legacy Wear Compose Material 2 imports
    for m in re.finditer(r"(?m)^\s*import\s+(androidx\.wear\.compose\.material\.(?!icons\b)\S+)", clean):
        stack.add("wear-m2-legacy")
        file_findings.append(
            Finding(
                rule="M3-WEAR-M2-IMPORT",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Legacy Wear Compose Material 2 import detected: {m.group(1)}",
                remediation="Migrate to androidx.wear.compose.material3.* for Wear OS Material 3 Expressive components.",
            )
        )

    is_token_file = TOKEN_FILE_RE.search(path.stem) is not None

    if not is_token_file:
        # 3. Raw Color(0x...) literals outside theme/token files
        for m in re.finditer(r"\bColor\(\s*0x[0-9A-Fa-f]{6,8}\s*\)", clean):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-RAW-COLOR",
                    severity="WARN",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"Raw color literal '{m.group(0)}' used outside a theme/token file.",
                    remediation="Bind UI surfaces and content to MaterialTheme.colorScheme semantic roles.",
                )
            )

        # 4. Hardcoded RoundedCornerShape(<n>.dp) outside theme/shape files
        for m in re.finditer(r"\bRoundedCornerShape\(\s*\d+(?:\.\d+)?\.dp\s*\)", clean):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-RAW-RADIUS",
                    severity="INFO",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"Hardcoded corner radius '{m.group(0)}' instead of reusable shape token.",
                    remediation="Prefer MaterialTheme.shapes (extraSmall, small, medium, large, extraLarge) for role consistency.",
                )
            )

        # 5. Hardcoded fontSize = <n>.sp outside typography/theme files
        for m in re.finditer(r"\bfontSize\s*=\s*\d+(?:\.\d+)?\.sp\b", clean):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-RAW-FONTSIZE",
                    severity="INFO",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"Hardcoded '{m.group(0)}' outside typography/theme definitions.",
                    remediation="Use MaterialTheme.typography semantic roles (Baseline / Emphasized) instead of ad-hoc font sizes.",
                )
            )

    # 6. IconButton / FAB with null contentDescription on inner Icon (balanced delimiter parsing)
    icon_ctrl_re = re.compile(
        r"\b(IconButton|FilledIconButton|FilledTonalIconButton|OutlinedIconButton|"
        r"FloatingActionButton|SmallFloatingActionButton|LargeFloatingActionButton)\s*(?=\()"
    )
    for m in icon_ctrl_re.finditer(clean):
        _, body, _ = _extract_call_and_lambda(clean, m.end())
        if body and re.search(r"\bIcon\s*\([^)]*contentDescription\s*=\s*null", body, re.S):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-ICON-A11Y",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"{m.group(1)} renders an Icon with contentDescription = null (missing accessible name).",
                    remediation="Provide a concise, localized contentDescription string for every icon-only interactive control.",
                )
            )

    # 7. Per-composable checks: competing FABs & illegal Extended FAB pairings
    for scope_offset, scope_body in _iter_kotlin_function_scopes(clean):
        fab_matches = list(re.finditer(r"\b(?:Small|Large|Extended)?FloatingActionButton\s*\(", scope_body))
        if len(fab_matches) > 1:
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-COMPETING-FAB",
                    severity="WARN",
                    file=rel,
                    line=_line_number(clean, scope_offset + fab_matches[1].start()),
                    message=f"Found {len(fab_matches)} FAB declarations in the same composable; check for competing primary FABs.",
                    remediation="Use at most one primary FAB per screen, or expand 2-6 secondary actions via an M3 Expressive FAB menu from a single standard FAB.",
                )
            )

        ext_fab = re.search(r"\bExtendedFloatingActionButton\s*\(", scope_body)
        if ext_fab:
            illegal_pair = re.search(
                r"\b(FloatingActionButtonMenu|HorizontalFloatingToolbar|VerticalFloatingToolbar)\b",
                scope_body,
            )
            if illegal_pair:
                file_findings.append(
                    Finding(
                        rule="M3-COMPOSE-EXTENDED-FAB-PAIRING",
                        severity="BLOCKER",
                        file=rel,
                        line=_line_number(clean, scope_offset + illegal_pair.start()),
                        message=f"ExtendedFloatingActionButton paired with {illegal_pair.group(1)} in the same composable.",
                        remediation="M3 Expressive FAB menus and Floating toolbars must pair strictly with a standard FAB, never an Extended FAB.",
                    )
                )

    # 8. Nested Card inside Card (balanced delimiter parsing)
    card_re = re.compile(r"\b(?:Elevated|Outlined)?Card\s*(?=\(|\{)")
    for m in card_re.finditer(clean):
        _, body, _ = _extract_call_and_lambda(clean, m.end())
        if body and card_re.search(body):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-NESTED-CARD",
                    severity="WARN",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="Nested Card detected inside another Card container.",
                    remediation="Replace nested cards with spacing, outlineVariant dividers, or surfaceContainer role hierarchy.",
                )
            )

    # 9. Legacy SegmentedButtonRow note
    for m in re.finditer(r"\b(?:SingleChoice|MultiChoice)SegmentedButtonRow\b", clean):
        file_findings.append(
            Finding(
                rule="M3-COMPOSE-LEGACY-SEGMENTED",
                severity="INFO",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Legacy {m.group(0)} detected.",
                remediation="For M3 Expressive (Compose M3 1.5+), prefer Connected ButtonGroup with shape-morphing toggle buttons.",
            )
        )

    # 10. Undersized clickable touch targets (< 48.dp)
    for m in re.finditer(r"\bModifier(?:\s*\.\s*[A-Za-z0-9_]+(?:\s*\([^)]*\)|\s*\{[^{}]*\})*)+", clean):
        chain = m.group(0)
        if not re.search(r"\.\s*clickable\b", chain) or "minimumInteractiveComponentSize" in chain:
            continue
        size_m = re.search(r"\.\s*(?:size|width|height)\(\s*(\d+(?:\.\d+)?)\.dp\s*\)", chain)
        if size_m and float(size_m.group(1)) < 48.0:
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-SMALL-TOUCH-TARGET",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"Clickable Modifier constrains target dimension to {size_m.group(1)}.dp (< 48.dp minimum touch target).",
                    remediation="Ensure interactive touch targets are at least 48.dp x 48.dp (e.g., use sizeIn(minWidth = 48.dp, minHeight = 48.dp) or minimumInteractiveComponentSize()).",
                )
            )

    # 11. Fixed Modifier.height(...) on Text (breaks 200% font scaling)
    for m in re.finditer(r"\bText\s*(?=\()", clean):
        args, _, _ = _extract_call_and_lambda(clean, m.end())
        if args and re.search(r"\.height\(\s*\d+(?:\.\d+)?\.dp\s*\)", args):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-FIXED-TEXT-HEIGHT",
                    severity="WARN",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="Text uses a fixed Modifier.height(...dp), which can clip content at 200% text scaling.",
                    remediation="Replace fixed height() on text containers with heightIn(min = ...dp) or intrinsic sizing.",
                )
            )

    # 12. NavigationBar overflow (> 5 items)
    for m in re.finditer(r"\bNavigationBar\s*(?=\(|\{)", clean):
        _, body, _ = _extract_call_and_lambda(clean, m.end())
        if body:
            items = re.findall(r"\bNavigationBarItem\s*\(", body)
            if len(items) > 5:
                file_findings.append(
                    Finding(
                        rule="M3-COMPOSE-NAVBAR-OVERFLOW",
                        severity="WARN",
                        file=rel,
                        line=_line_number(clean, m.start()),
                        message=f"NavigationBar contains {len(items)} NavigationBarItem destinations (M3 recommends 3-5).",
                        remediation="Limit NavigationBar to 3-5 top-level destinations or transition to a NavigationRail / NavigationDrawer.",
                    )
                )

    # 13. Effects animations (color/alpha) configured with overshooting bouncy springs
    for m in re.finditer(r"\banimateColorAsState\s*(?=\()", clean):
        args, _, _ = _extract_call_and_lambda(clean, m.end())
        if args and (
            re.search(r"DampingRatio(?:High|Medium|Low)Bouncy", args)
            or any(float(val) < 1.0 for val in re.findall(r"dampingRatio\s*=\s*(0?\.\d+)f?", args))
        ):
            file_findings.append(
                Finding(
                    rule="M3-COMPOSE-BOUNCY-EFFECTS-SPRING",
                    severity="WARN",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="animateColorAsState uses an underdamped/bouncy spring (dampingRatio < 1.0).",
                    remediation="M3 Effects springs (color, opacity) must be critically damped (dampingRatio = 1.0f / MotionScheme effectsSpec) so color never overshoots.",
                )
            )

    findings.extend(_filter_suppressed(file_findings, raw_text))


def _audit_web_style_file(
    path: Path,
    rel: str,
    raw_text: str,
    stack: set[str],
    findings: list[Finding],
    web_ctx: dict[str, Any],
) -> None:
    clean = strip_css_comments(raw_text)
    file_findings: list[Finding] = []

    has_m3_tokens = "--md-sys-color-" in clean or "--md-ref-" in clean or "--mat-sys-" in clean
    if has_m3_tokens:
        stack.add("m3-css-tokens")
        web_ctx["token_files"].append(rel)

        # Contrast checks on declared --md-sys-color-* / --mat-sys-* pairs (with var() + @media context + exact lines)
        for issue in audit_css_tokens(raw_text):
            file_findings.append(
                Finding(
                    rule="M3-WEB-TOKEN-CONTRAST",
                    severity="BLOCKER",
                    file=rel,
                    line=issue["line"],
                    message=(
                        f"Contrast failure in '{issue['selector']}': {issue['pair']} "
                        f"({issue['fg']} on {issue['bg']}) is {issue['ratio']}:1 (< {issue['required']}:1)."
                    ),
                    remediation="Adjust semantic token luminance so foreground/background pairs meet >= 4.5:1 (or >= 3.0:1 for outline, >= 7.0:1 for high contrast).",
                )
            )

    if re.search(r"prefers-color-scheme\s*:\s*dark|data-theme\s*=\s*['\"]?dark|\.dark\b", clean, re.IGNORECASE):
        web_ctx["has_dark"] = True
    if re.search(r"@keyframes\b|transition\s*:|animation\s*:", clean):
        web_ctx["has_anim"] = True
        if web_ctx["first_anim_file"] is None:
            web_ctx["first_anim_file"] = rel
    if "prefers-reduced-motion" in clean:
        web_ctx["has_reduced_motion"] = True

    # Unconditional legacy MDC-Web check (even inside theme.scss or mid-migration files!)
    for m in re.finditer(r"@material/mdc-|material-components-web", clean):
        stack.add("mdc-legacy")
        file_findings.append(
            Finding(
                rule="M3-WEB-MDC-LEGACY",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Archived legacy Material Components Web reference: '{m.group(0)}'.",
                remediation="Migrate away from archived MDC-Web to semantic M3 CSS tokens, Angular Material M3, or verified M3 components.",
            )
        )

    # Angular Material M2 / legacy mixins in SCSS
    for m in re.finditer(r"\bmat\.(?:define-light-theme|define-dark-theme|legacy-core|all-legacy-component-themes)\b|\bmat-legacy-[a-z0-9-]+\b", clean):
        stack.add("angular-material")
        file_findings.append(
            Finding(
                rule="M3-ANGULAR-LEGACY-M2",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Deprecated Angular Material M2/legacy API detected: '{m.group(0)}'.",
                remediation="Migrate to Angular Material M3 theming (mat.theme(...) and --mat-sys-* CSS system variables).",
            )
        )

    # Suppressed focus outline without :focus-visible replacement
    for m in re.finditer(r"([^{}]+)\{([^{}]*outline\s*:\s*(?:none|0)\b[^{}]*)\}", clean, re.S):
        sel = m.group(1)
        body = m.group(2)
        if ":focus" in sel and ":focus-visible" not in sel and "box-shadow" not in body and "border" not in body:
            if ":focus-visible" not in clean:
                file_findings.append(
                    Finding(
                        rule="M3-WEB-OUTLINE-NONE",
                        severity="WARN",
                        file=rel,
                        line=_line_number(clean, m.start()),
                        message="Focus outline removed via 'outline: none/0' without a visible :focus-visible indicator.",
                        remediation="Preserve visible keyboard focus indicators (pair :focus-visible ring with M3 0.10 focus state layer).",
                    )
                )

    findings.extend(_filter_suppressed(file_findings, raw_text))


def _audit_web_markup_file(path: Path, rel: str, raw_text: str, stack: set[str], findings: list[Finding]) -> None:
    clean = _mask_html_comments(_mask_c_style_comments(raw_text))
    file_findings: list[Finding] = []

    if "@material/web" in clean or "<md-" in clean:
        stack.add("material-web")
    if "@angular/material" in clean or re.search(r"\bmat-(?:icon-button|fab|button|flat-button|raised-button)\b", clean):
        stack.add("angular-material")

    # 1. Archived MDC-Web imports
    for m in re.finditer(r"""['"](?:material-components-web|@material/mdc-[^'"]+)['"]""", clean):
        stack.add("mdc-legacy")
        file_findings.append(
            Finding(
                rule="M3-WEB-MDC-LEGACY",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Archived legacy Material Components Web import: {m.group(0)}",
                remediation="Replace archived material-components-web packages with semantic M3 components/tokens.",
            )
        )

    # 2. Deprecated Angular Material legacy imports / classes
    for m in re.finditer(r"""@angular/material/legacy-[a-z0-9-]+|\bmat-legacy-[a-z0-9-]+\b""", clean):
        stack.add("angular-material")
        file_findings.append(
            Finding(
                rule="M3-ANGULAR-LEGACY-M2",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Deprecated Angular Material legacy API/class detected: '{m.group(0)}'.",
                remediation="Migrate to standard MDC/M3 @angular/material components and M3 tokens.",
            )
        )

    # 3. Icon-only @material/web controls missing accessible name
    md_icon_re = re.compile(
        r"<(md-(?:filled-tonal-|filled-|outlined-)?icon-button|md-fab)\b([^>]*)>",
        re.IGNORECASE | re.S,
    )
    for m in md_icon_re.finditer(clean):
        tag = m.group(1).lower()
        attrs = m.group(2)
        has_name = bool(re.search(r"\b(?:aria-label|aria-labelledby|title)\s*=", attrs, re.IGNORECASE))
        if tag == "md-fab" and re.search(r"\blabel\s*=", attrs, re.IGNORECASE):
            has_name = True
        if not has_name:
            file_findings.append(
                Finding(
                    rule="M3-WEB-ICON-A11Y",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message=f"<{tag}> is missing an accessible name (aria-label, aria-labelledby, or title).",
                    remediation="Add a clear, localized aria-label attribute to every icon-only control.",
                )
            )

    # 4. Angular Material <button mat-icon-button> / <button mat-fab> missing accessible name
    for m in re.finditer(r"<button\b([^>]*\bmat-(?:icon-button|mini-fab|fab)\b[^>]*)>", clean, re.IGNORECASE | re.S):
        attrs = m.group(1)
        if not re.search(r"(?:\[attr\.)?(?:aria-label|aria-labelledby|title)\]?\s*=", attrs, re.IGNORECASE):
            file_findings.append(
                Finding(
                    rule="M3-WEB-ICON-A11Y",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="Angular Material icon-only <button> is missing an accessible name (aria-label / title).",
                    remediation="Provide aria-label or [attr.aria-label] for every icon-only Angular Material button.",
                )
            )

    # 5. Native <button> containing only a Material Symbols icon span without accessible name
    for m in re.finditer(
        r"<button\b([^>]*)>\s*<(?:span|i)\b[^>]*class\s*=\s*['\"][^'\"]*material-(?:symbols|icons)[^'\"]*['\"][^>]*>[^<]*</(?:span|i)>\s*</button>",
        clean,
        re.IGNORECASE | re.S,
    ):
        attrs = m.group(1)
        if not re.search(r"\b(?:aria-label|aria-labelledby|title)\s*=", attrs, re.IGNORECASE):
            file_findings.append(
                Finding(
                    rule="M3-WEB-ICON-A11Y",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="Icon-only Material Symbols <button> is missing an accessible name (aria-label / title).",
                    remediation="Add aria-label to the <button> and aria-hidden='true' to the decorative icon glyph.",
                )
            )

    # 6. Viewport meta disabling zoom (blocks 200% scaling accessibility)
    for m in re.finditer(r"<meta\b[^>]*name\s*=\s*['\"]viewport['\"][^>]*>", clean, re.IGNORECASE | re.S):
        tag_text = m.group(0)
        if re.search(r"user-scalable\s*=\s*(?:no|0)\b|maximum-scale\s*=\s*1(?:\.0+)?\b", tag_text, re.IGNORECASE):
            file_findings.append(
                Finding(
                    rule="M3-WEB-ZOOM-DISABLED",
                    severity="BLOCKER",
                    file=rel,
                    line=_line_number(clean, m.start()),
                    message="Viewport meta tag disables user zoom (user-scalable=no or maximum-scale=1).",
                    remediation="Allow users to zoom to at least 200% by removing user-scalable=no and maximum-scale=1.",
                )
            )

    findings.extend(_filter_suppressed(file_findings, raw_text))


def _audit_flutter_file(path: Path, rel: str, raw_text: str, stack: set[str], findings: list[Finding]) -> None:
    clean = _mask_c_style_comments(raw_text)
    file_findings: list[Finding] = []

    if "package:flutter/material.dart" in clean:
        stack.add("flutter")

    for m in re.finditer(r"\buseMaterial3\s*:\s*false\b", clean):
        file_findings.append(
            Finding(
                rule="M3-FLUTTER-M2-OPT-OUT",
                severity="BLOCKER",
                file=rel,
                line=_line_number(clean, m.start()),
                message="Flutter ThemeData explicitly opts out of Material 3 (useMaterial3: false).",
                remediation="Enable Material 3 (useMaterial3: true, default in modern Flutter) and migrate ColorScheme/widgets.",
            )
        )

    for m in re.finditer(r"\b(RaisedButton|FlatButton|OutlineButton)\s*\(", clean):
        file_findings.append(
            Finding(
                rule="M3-FLUTTER-M2-WIDGET",
                severity="WARN",
                file=rel,
                line=_line_number(clean, m.start()),
                message=f"Deprecated Flutter Material 2 button '{m.group(1)}' detected.",
                remediation="Replace with Material 3 FilledButton, ElevatedButton, TextButton, or OutlinedButton.",
            )
        )

    findings.extend(_filter_suppressed(file_findings, raw_text))


def audit_path(target: Path) -> dict[str, Any]:
    root = target.resolve()
    if not root.exists():
        raise FileNotFoundError(f"Audit target does not exist: {target}")

    ignore_patterns = _load_ignore_patterns(root)
    files = _iter_files(root, ignore_patterns)
    stack: set[str] = set()
    findings: list[Finding] = []
    scanned_files = 0
    web_ctx: dict[str, Any] = {
        "token_files": [],
        "has_dark": False,
        "has_anim": False,
        "first_anim_file": None,
        "has_reduced_motion": False,
    }

    for f in files:
        ext = f.suffix.lower()
        name_low = f.name.lower()
        is_manifest = name_low in MANIFEST_NAMES
        if not is_manifest and ext not in (COMPOSE_EXTS | WEB_STYLE_EXTS | WEB_MARKUP_EXTS | FLUTTER_EXTS):
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        scanned_files += 1
        rel = f.name if root.is_file() else f.relative_to(root).as_posix()

        if is_manifest:
            _audit_manifest_file(f, rel, text, stack, findings)
            # build.gradle.kts is also .kts — avoid running Compose screen checks on Gradle build scripts
            continue

        if ext in COMPOSE_EXTS:
            _audit_compose_file(f, rel, text, stack, findings)
        elif ext in WEB_STYLE_EXTS:
            _audit_web_style_file(f, rel, text, stack, findings, web_ctx)
        elif ext in WEB_MARKUP_EXTS:
            _audit_web_markup_file(f, rel, text, stack, findings)
        elif ext in FLUTTER_EXTS:
            _audit_flutter_file(f, rel, text, stack, findings)

    # Project-level Web parity checks (prevents false positives on split tokens-light.css + tokens-dark.css)
    if web_ctx["token_files"]:
        primary_token_file = web_ctx["token_files"][0]
        if not web_ctx["has_dark"]:
            findings.append(
                Finding(
                    rule="M3-WEB-MISSING-DARK",
                    severity="WARN",
                    file=primary_token_file,
                    line=1,
                    message="M3 semantic color tokens defined across project without any dark theme scope.",
                    remediation="Add @media (prefers-color-scheme: dark) and/or [data-theme='dark'] semantic token overrides.",
                )
            )
        if web_ctx["has_anim"] and not web_ctx["has_reduced_motion"]:
            findings.append(
                Finding(
                    rule="M3-WEB-MISSING-REDUCED-MOTION",
                    severity="WARN",
                    file=web_ctx["first_anim_file"] or primary_token_file,
                    line=1,
                    message="Animations/transitions defined in project alongside M3 tokens without any prefers-reduced-motion guard.",
                    remediation="Add @media (prefers-reduced-motion: reduce) fallbacks preserving state comprehension.",
                )
            )

    counts = {"BLOCKER": 0, "WARN": 0, "INFO": 0}
    for item in findings:
        counts[item.severity] = counts.get(item.severity, 0) + 1

    return {
        "target": str(root),
        "scanned_files": scanned_files,
        "detected_stack": sorted(stack),
        "summary": counts,
        "approval_blocked": counts["BLOCKER"] > 0,
        "findings": [asdict(f) for f in findings],
    }


def format_sarif(result: dict[str, Any], tool_version: str = "2.0.0") -> str:
    """Serialize audit findings to an OASIS SARIF v2.1.0 JSON envelope for GitHub Code Scanning / CI."""
    sev_to_level = {"BLOCKER": "error", "WARN": "warning", "INFO": "note"}
    used_rules = sorted({f["rule"] for f in result["findings"]})
    rules_payload = []
    for rule_id in used_rules:
        meta = RULE_METADATA.get(rule_id, {"short": rule_id, "severity": "WARN"})
        rules_payload.append(
            {
                "id": rule_id,
                "name": rule_id,
                "shortDescription": {"text": meta["short"]},
                "defaultConfiguration": {"level": sev_to_level.get(meta["severity"], "warning")},
            }
        )

    sarif_results = []
    for f in result["findings"]:
        sarif_results.append(
            {
                "ruleId": f["rule"],
                "level": sev_to_level.get(f["severity"], "warning"),
                "message": {"text": f"{f['message']} Remediation: {f['remediation']}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": f["file"]},
                            "region": {"startLine": max(1, int(f["line"]))},
                        }
                    }
                ],
            }
        )

    sarif_doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "Antigravity M3 Static Auditor",
                        "informationUri": "https://github.com/webdotpulse/material-design-3-ui-skill",
                        "version": tool_version,
                        "rules": rules_payload,
                    }
                },
                "results": sarif_results,
            }
        ],
    }
    return json.dumps(sarif_doc, indent=2) + "\n"


def format_markdown_report(result: dict[str, Any]) -> str:
    """Render an executive Markdown audit summary suitable for PR comments and M3 Self-Audit handoff."""
    summary = result["summary"]
    gate = "BLOCKED (unresolved release blockers)" if result["approval_blocked"] else "PASS (static gate clear)"
    stack_str = ", ".join(f"`{s}`" for s in result["detected_stack"]) if result["detected_stack"] else "_none detected_"

    lines = [
        "# Antigravity M3 Static Audit Report",
        "",
        f"- **Target:** `{result['target']}`",
        f"- **Files scanned:** `{result['scanned_files']}`",
        f"- **Detected stack:** {stack_str}",
        f"- **Release gate:** **{gate}**",
        f"- **Findings:** `{summary['BLOCKER']}` BLOCKER · `{summary['WARN']}` WARN · `{summary['INFO']}` INFO",
        "",
    ]

    if not result["findings"]:
        lines.append("No static Material Design 3 violations detected.")
    else:
        lines.extend(
            [
                "## Findings",
                "",
                "| Severity | Rule | Location | Issue & Semantic M3 Remediation |",
                "| :---: | :--- | :--- | :--- |",
            ]
        )
        for f in result["findings"]:
            msg = f["message"].replace("|", "\\|")
            rem = f["remediation"].replace("|", "\\|")
            lines.append(
                f"| **{f['severity']}** | `{f['rule']}` | `{f['file']}:{f['line']}` | {msg}<br>**Fix:** {rem} |"
            )

    a11y_rules = {"M3-COMPOSE-ICON-A11Y", "M3-COMPOSE-SMALL-TOUCH-TARGET", "M3-WEB-TOKEN-CONTRAST", "M3-WEB-ICON-A11Y", "M3-WEB-ZOOM-DISABLED"}
    comp_rules = {"M3-COMPOSE-M2-IMPORT", "M3-WEAR-M2-IMPORT", "M3-DEP-COMPOSE-M2", "M3-DEP-WEAR-M2", "M3-DEP-MDC-LEGACY", "M3-WEB-MDC-LEGACY", "M3-ANGULAR-LEGACY-M2", "M3-COMPOSE-EXTENDED-FAB-PAIRING", "M3-FLUTTER-M2-OPT-OUT"}
    hit_rules = {f["rule"] for f in result["findings"]}

    a11y_hint = "0 (static BLOCKER)" if (hit_rules & a11y_rules) else "review"
    comp_hint = "0 (static BLOCKER)" if (hit_rules & comp_rules) else "review"

    lines.extend(
        [
            "",
            "## 8-Category M3 Self-Audit Scaffold (`0` / `1` / `2`)",
            "",
            "| Category | Status / Score | Notes |",
            "| :--- | :---: | :--- |",
            "| Task clarity | _review_ | Verify primary user goal and CTA |",
            "| Information hierarchy | _review_ | Verify grouping and visual emphasis |",
            f"| Component semantics | **{comp_hint}** | Controls match actual behavior; zero M2 leakage |",
            "| Token discipline | _review_ | Semantic roles used consistently across light/dark |",
            "| Adaptive behavior | _review_ | Compact through Extra large window adaptation |",
            "| States & feedback | _review_ | Default, hover/focus/pressed/dragged, loading, error recovery |",
            f"| Accessibility | **{a11y_hint}** | Targets, contrast, names, focus, scaling, reduced motion |",
            "| Expressive restraint | _review_ | Selective focal expression; critically damped effects springs |",
            "",
        ]
    )
    return "\n".join(lines)
