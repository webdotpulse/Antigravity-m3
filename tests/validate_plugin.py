#!/usr/bin/env python3
"""Static schema, cross-link, guardrail, Python 3.10 compatibility, golden fixture, and functional CLI validator."""
from __future__ import annotations

import ast
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_JSON = ROOT / "plugin.json"
SKILLS_DIR = ROOT / "skills"
AGENTS_DIR = ROOT / "agents"
SCRIPTS_DIR = ROOT / "scripts"
REFS_DIR = SKILLS_DIR / "m3" / "references"
FIXTURES_DIR = ROOT / "tests" / "fixtures"

ALLOWED_ANTIGRAVITY_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

EXPECTED_SKILLS = {
    "m3",
    "m3-design",
    "m3-audit",
    "m3-tokens",
    "m3-adaptive",
    "m3-handoff",
    "m3-migrate",
}

EXPECTED_AGENTS = {
    "m3-architect",
    "m3-tokens",
    "m3-a11y",
    "m3-auditor",
}

EXPECTED_SCRIPTS = {
    "agy-m3",
    "agy-m3.cmd",
    "m3_cli.py",
    "m3_tokens.py",
    "m3_preview.py",
    "m3_audit.py",
}

EXPECTED_REF_COUNT = 16

FORBIDDEN_LEGACY_PATHS = (
    ".claude-plugin",
    ".codex",
    ".opencode",
    ".antigravity-plugin",
    "commands",
    "SKILL.md",
    "skill-files.txt",
    "references",
)

# APIs introduced in Python 3.11+ that break declared Python 3.10 compatibility
PY311_ONLY_CALLS = {
    ("math", "cbrt"),
    ("math", "exp2"),
    ("itertools", "batched"),
    ("datetime", "UTC"),
}
PY311_ONLY_MODULES = {"tomllib", "wsgiref.types"}

errors: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def parse_frontmatter(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    require(text.startswith("---\n"), f"{path.relative_to(ROOT)} must start with YAML frontmatter")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    require(match is not None, f"{path.relative_to(ROOT)} frontmatter is malformed")
    return (match.group(1) if match else ""), text


def check_py310_compatibility() -> None:
    """AST-scan scripts/*.py to ensure no Python 3.11+-only stdlib APIs break 3.10 compatibility."""
    for py_file in sorted(SCRIPTS_DIR.glob("*.py")):
        src = py_file.read_text(encoding="utf-8")
        try:
            tree = ast.parse(src, filename=str(py_file))
        except SyntaxError as exc:
            require(False, f"Syntax error in {py_file.name}: {exc}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    require(
                        alias.name not in PY311_ONLY_MODULES,
                        f"{py_file.name} imports Python 3.11+ module '{alias.name}'",
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.module in PY311_ONLY_MODULES:
                    require(False, f"{py_file.name} imports Python 3.11+ module '{node.module}'")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                pair = (node.value.id, node.attr)
                require(
                    pair not in PY311_ONLY_CALLS,
                    f"{py_file.name}:{node.lineno} uses Python 3.11+ API '{pair[0]}.{pair[1]}'",
                )


def run_cli_functional_tests() -> None:
    """Exercise m3_tokens.py, m3_preview.py, m3_audit.py, and m3_cli.py end-to-end with zero external deps."""
    sys.dont_write_bytecode = True
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))

    import m3_audit  # noqa: E402
    import m3_cli  # noqa: E402
    import m3_preview  # noqa: E402
    import m3_tokens  # noqa: E402

    # 1. Exact WCAG 2.2 luminance contrast + alpha compositing + color format parsing
    c_bw = m3_tokens.evaluate_contrast("#000000", "#FFFFFF")
    require(c_bw["ratio"] == 21.0 and c_bw["aaa_normal_text"], f"Expected 21.0:1 for black/white, got {c_bw}")

    c_m3 = m3_tokens.evaluate_contrast("#FFFFFF", "0xFF6750A4")
    require(6.4 <= c_m3["ratio"] <= 6.5 and c_m3["aa_normal_text"], f"Unexpected contrast for #FFF on 0xFF6750A4: {c_m3}")

    c_hsl = m3_tokens.evaluate_contrast("hsl(0, 0%, 100%)", "rebeccapurple")
    require(c_hsl["ratio"] >= 7.0 and c_hsl["aaa_normal_text"], f"Unexpected hsl/named contrast: {c_hsl}")

    c_oklch = m3_tokens.evaluate_contrast("oklch(0.20 0.02 260)", "oklch(0.98 0.01 260)")
    require(c_oklch["aa_normal_text"], f"Expected oklch high-contrast pair to pass AA: {c_oklch}")

    # Alpha-composited foreground: rgba(0,0,0,0.38) over #FFFFFF -> #9E9E9E (~2.68:1, fails AA & AA-large)
    c_alpha = m3_tokens.evaluate_contrast("rgba(0, 0, 0, 0.38)", "#FFFFFF")
    require(
        2.5 <= c_alpha["ratio"] <= 2.9 and not c_alpha["aa_large_and_ui"] and "foreground_composited" in c_alpha,
        f"Alpha compositing contrast incorrect: {c_alpha}",
    )

    # CLI contrast gate levels & clean error handling
    old_stdout, old_stderr = sys.stdout, sys.stderr
    try:
        sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
        rc_aa_fail = m3_cli.main(["contrast", "--fg", "#767676", "--bg", "#CCCCCC", "--level", "aa"])
        rc_aal_pass = m3_cli.main(["contrast", "--fg", "#757575", "--bg", "#FFFFFF", "--level", "aa-large"])
        rc_bad_col = m3_cli.main(["contrast", "--fg", "not-a-color", "--bg", "#FFFFFF"])
        rc_bad_path = m3_cli.main(["audit", str(ROOT / "definitely_missing_path_xyz")])
        rc_doc = m3_cli.cmd_doctor(as_json=True)
    finally:
        sys.stdout, sys.stderr = old_stdout, old_stderr

    require(rc_aa_fail == 1, f"Expected contrast --level aa failure to exit 1, got {rc_aa_fail}")
    require(rc_aal_pass == 0, f"Expected contrast --level aa-large pass to exit 0, got {rc_aal_pass}")
    require(rc_bad_col == 2, f"Expected invalid color to exit cleanly with code 2, got {rc_bad_col}")
    require(rc_bad_path == 2, f"Expected nonexistent audit path to exit cleanly with code 2, got {rc_bad_path}")
    require(rc_doc == 0, f"agy-m3 doctor returned non-zero status: {rc_doc}")

    # 2. Exhaustive token generation contrast guarantee across seeds x variants x tiers x light/dark
    for seed in ("#6750A4", "#006874", "#FFEA00", "#00E676", "#111111", "#808080"):
        for variant in m3_tokens.SCHEME_VARIANTS:
            for tier in ("standard", "medium", "high"):
                bundle = m3_tokens.build_token_bundle(seed, tier, variant)
                for mode in ("light", "dark"):
                    scheme = bundle["schemes"][mode]
                    require(len(scheme) == 44, f"Expected 44 M3 color roles for {seed}/{variant}/{tier}/{mode}, got {len(scheme)}")
                    ver = bundle["contrastVerification"][mode]
                    require(
                        ver["passed"],
                        f"Generated M3 scheme failed contrast verification ({seed}/{variant}/{tier}/{mode}): {ver['failures']}",
                    )

    # Neutral/achromatic seed in tonal-spot must remain pure grayscale (zero mustard-gold chroma drift)
    neutral_scheme = m3_tokens.generate_color_scheme("#111111", "light", "standard", "tonal-spot")
    nr, ng, nb = m3_tokens.parse_color(neutral_scheme["primary"])
    require(nr == ng == nb, f"Achromatic seed #111111 produced chromatic primary {neutral_scheme['primary']}")

    # 3. All 7 token export formats + dark high-contrast cascade check + self-audit cleanliness
    css_out = m3_tokens.format_css("#006874", "standard", "tonal-spot")
    for expected_token in (
        '[data-theme="light"]',
        "--md-sys-color-primary-fixed:",
        "--md-sys-color-inverse-surface:",
        "--md-sys-color-scrim:",
        "--md-sys-state-hover-opacity: 0.08;",
        "--md-sys-typescale-display-large-emphasized-size:",
        "--md-sys-typescale-body-large-tracking:",
        "--md-sys-shape-corner-extra-large-increased:",
        "--md-sys-motion-expressive-fast-spatial-damping:",
        "@media (prefers-color-scheme: dark)",
        "@media (prefers-contrast: more)",
        "@media (prefers-color-scheme: dark) and (prefers-contrast: more)",
        "@media (prefers-reduced-motion: reduce)",
    ):
        require(expected_token in css_out, f"Missing expected CSS token output: {expected_token}")
    require(
        len(m3_tokens.audit_css_tokens(css_out)) == 0,
        f"Generated CSS tokens failed self contrast audit: {m3_tokens.audit_css_tokens(css_out)}",
    )

    compose_out = m3_tokens.format_compose("#006874", "high", "expressive")
    for expected_snippet in (
        "lightColorScheme(",
        "darkColorScheme(",
        "AppLightMediumContrastColorScheme",
        "AppDarkHighContrastColorScheme",
        "primaryFixed =",
        "inverseSurface =",
        "background =",
        "onBackground =",
        "surfaceVariant =",
        "surfaceTint =",
        "AppShapes = Shapes(",
        "AppTypography = Typography(",
        "MotionScheme.expressive()",
    ):
        require(expected_snippet in compose_out, f"Missing expected Compose token output: {expected_snippet}")

    dtcg_doc = json.loads(m3_tokens.format_dtcg("#006874", "standard", "tonal-spot"))
    require(
        dtcg_doc["color"]["light"]["primary"]["$type"] == "color"
        and "lightHighContrast" in dtcg_doc["color"]
        and "typography" in dtcg_doc,
        "DTCG export missing required $type/$value or high-contrast sections",
    )

    tw_out = m3_tokens.format_tailwind("#006874", "standard", "vibrant")
    require("@theme inline {" in tw_out and "--color-primary: var(--md-sys-color-primary);" in tw_out, "Tailwind v4 export invalid")

    ng_out = m3_tokens.format_angular("#006874", "standard", "tonal-spot")
    require("@use '@angular/material' as mat;" in ng_out and "--mat-sys-primary:" in ng_out, "Angular Material export invalid")

    fl_out = m3_tokens.format_flutter("#006874", "standard", "tonal-spot")
    require("useMaterial3: true" in fl_out and "appLightHighContrastColorScheme" in fl_out, "Flutter export invalid")

    # 4. Offline HTML visual specimen generator
    preview_html = m3_preview.generate_preview_html("#006874", "expressive")
    require(
        "<!DOCTYPE html>" in preview_html
        and 'data-mode="dark"' in preview_html
        and 'data-tier="high"' in preview_html
        and "http://" not in preview_html
        and "https://" not in preview_html,
        "HTML preview missing interactive toggles or contains unexpected external URLs",
    )

    # 5. Realistic golden audit fixtures (Compose, Wear, Web, Angular, Flutter + suppressions + SARIF/MD)
    compose_bad = m3_audit.audit_path(FIXTURES_DIR / "compose_bad")
    compose_bad_rules = {f["rule"] for f in compose_bad["findings"]}
    expected_compose_bad = {
        "M3-DEP-COMPOSE-M2",
        "M3-DEP-WEAR-M2",
        "M3-COMPOSE-M2-IMPORT",
        "M3-WEAR-M2-IMPORT",
        "M3-COMPOSE-RAW-COLOR",
        "M3-COMPOSE-RAW-RADIUS",
        "M3-COMPOSE-RAW-FONTSIZE",
        "M3-COMPOSE-ICON-A11Y",
        "M3-COMPOSE-COMPETING-FAB",
        "M3-COMPOSE-EXTENDED-FAB-PAIRING",
        "M3-COMPOSE-NESTED-CARD",
        "M3-COMPOSE-LEGACY-SEGMENTED",
        "M3-COMPOSE-SMALL-TOUCH-TARGET",
        "M3-COMPOSE-FIXED-TEXT-HEIGHT",
        "M3-COMPOSE-NAVBAR-OVERFLOW",
        "M3-COMPOSE-BOUNCY-EFFECTS-SPRING",
    }
    missing_c = sorted(expected_compose_bad - compose_bad_rules)
    require(not missing_c, f"compose_bad golden fixture missed rules: {missing_c}")
    require(compose_bad["approval_blocked"], "compose_bad fixture must block approval")

    # Inline suppression check: BadScreen.kt has 2 raw colors, 1 suppressed via m3-audit-ignore
    raw_color_hits = [f for f in compose_bad["findings"] if f["rule"] == "M3-COMPOSE-RAW-COLOR"]
    require(len(raw_color_hits) == 1, f"Expected 1 unsuppressed M3-COMPOSE-RAW-COLOR finding, got {len(raw_color_hits)}")

    # material-icons-extended must NOT be flagged as M3-DEP-COMPOSE-M2
    dep_m2_hits = [f for f in compose_bad["findings"] if f["rule"] == "M3-DEP-COMPOSE-M2"]
    require(len(dep_m2_hits) == 1, f"Expected exactly 1 M3-DEP-COMPOSE-M2 finding, got {len(dep_m2_hits)}")

    compose_good = m3_audit.audit_path(FIXTURES_DIR / "compose_good")
    require(len(compose_good["findings"]) == 0, f"compose_good golden fixture produced unexpected findings: {compose_good['findings']}")

    web_bad = m3_audit.audit_path(FIXTURES_DIR / "web_bad")
    web_bad_rules = {f["rule"] for f in web_bad["findings"]}
    expected_web_bad = {
        "M3-DEP-MDC-LEGACY",
        "M3-WEB-MDC-LEGACY",
        "M3-ANGULAR-LEGACY-M2",
        "M3-WEB-TOKEN-CONTRAST",
        "M3-WEB-MISSING-DARK",
        "M3-WEB-MISSING-REDUCED-MOTION",
        "M3-WEB-OUTLINE-NONE",
        "M3-WEB-ICON-A11Y",
        "M3-WEB-ZOOM-DISABLED",
    }
    missing_w = sorted(expected_web_bad - web_bad_rules)
    require(not missing_w, f"web_bad golden fixture missed rules: {missing_w}")
    icon_hits = [f for f in web_bad["findings"] if f["rule"] == "M3-WEB-ICON-A11Y"]
    require(len(icon_hits) == 3, f"Expected 3 Web/Angular/Material-Symbols icon a11y findings, got {len(icon_hits)}")
    contrast_hits = [f for f in web_bad["findings"] if f["rule"] == "M3-WEB-TOKEN-CONTRAST"]
    require(len(contrast_hits) >= 1 and contrast_hits[0]["line"] > 1, f"Expected exact line > 1 on M3-WEB-TOKEN-CONTRAST: {contrast_hits}")

    web_good = m3_audit.audit_path(FIXTURES_DIR / "web_good")
    require(len(web_good["findings"]) == 0, f"web_good golden fixture produced unexpected findings: {web_good['findings']}")

    flutter_bad = m3_audit.audit_path(FIXTURES_DIR / "flutter_bad")
    fl_rules = {f["rule"] for f in flutter_bad["findings"]}
    require(
        {"M3-FLUTTER-M2-OPT-OUT", "M3-FLUTTER-M2-WIDGET"}.issubset(fl_rules),
        f"flutter_bad fixture missed expected rules: {fl_rules}",
    )

    # 6. SARIF v2.1.0 and Markdown report formats
    sarif_doc = json.loads(m3_audit.format_sarif(compose_bad))
    require(
        sarif_doc.get("version") == "2.1.0"
        and len(sarif_doc["runs"][0]["results"]) == len(compose_bad["findings"])
        and len(sarif_doc["runs"][0]["tool"]["driver"]["rules"]) >= len(expected_compose_bad),
        "SARIF v2.1.0 output structure or counts invalid",
    )

    md_report = m3_audit.format_markdown_report(compose_bad)
    require(
        "# Antigravity M3 Static Audit Report" in md_report
        and "8-Category M3 Self-Audit Scaffold" in md_report
        and "BLOCKED" in md_report,
        "Markdown audit report missing expected sections",
    )


def main() -> int:
    # 1. plugin.json schema compliance
    require(PLUGIN_JSON.is_file(), "plugin.json is missing at repository root")
    plugin: dict[str, object] = {}
    if PLUGIN_JSON.is_file():
        try:
            plugin = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            require(False, f"plugin.json is invalid JSON: {exc}")

    if plugin:
        unknown_keys = sorted(set(plugin) - ALLOWED_ANTIGRAVITY_PLUGIN_KEYS)
        require(
            not unknown_keys,
            f"Unknown plugin.json fields silently dropped by Antigravity: {unknown_keys}",
        )
        require(plugin.get("name") == "antigravity-m3", "plugin.json name must be 'antigravity-m3'")
        require(plugin.get("displayName") == "Antigravity M3", "plugin.json displayName must be 'Antigravity M3'")

        version = plugin.get("version")
        require(
            isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+", version) is not None,
            "plugin.json version must be a semantic version string (X.Y.Z)",
        )

        desc = plugin.get("description", "")
        require(isinstance(desc, str) and 20 <= len(desc) < 500, f"plugin.json description must be 20..499 chars (got {len(str(desc))})")

        logo = plugin.get("logo")
        require(isinstance(logo, str) and logo.endswith(".svg"), "plugin.json logo must point to a relative .svg asset")
        if isinstance(logo, str):
            logo_path = ROOT / logo
            require(logo_path.is_file() and not logo_path.is_symlink(), f"Logo asset missing or symlinked: {logo}")
            if logo_path.is_file():
                svg_text = logo_path.read_text(encoding="utf-8")
                require('viewBox="0 0 128 128"' in svg_text, "assets/logo.svg must declare a square 128x128 viewBox")

        prompts = plugin.get("suggestedPrompts")
        require(
            isinstance(prompts, list) and len(prompts) == 3 and all(isinstance(p, str) and p.strip() for p in prompts),
            "plugin.json suggestedPrompts must contain exactly 3 non-empty strings",
        )

        author = plugin.get("author")
        require(
            isinstance(author, dict)
            and bool(author.get("name"))
            and isinstance(author.get("url"), str)
            and str(author.get("url")).startswith("https://"),
            "plugin.json author must have name and https:// url",
        )
        for url_field in ("homepage", "repository"):
            val = plugin.get(url_field)
            require(
                isinstance(val, str) and val.startswith("https://"),
                f"plugin.json {url_field} must be an https:// URL",
            )

        if isinstance(desc, str):
            skill_claim = re.search(r"(\d+)\s+sub-skills", desc)
            agent_claim = re.search(r"(\d+)\s+specialist sub-agents", desc)
            ref_claim = re.search(r"(\d+)\s+progressive-disclosure references", desc)
            require(
                skill_claim is not None and int(skill_claim.group(1)) == len(EXPECTED_SKILLS),
                f"plugin.json description must declare {len(EXPECTED_SKILLS)} sub-skills",
            )
            require(
                agent_claim is not None and int(agent_claim.group(1)) == len(EXPECTED_AGENTS),
                f"plugin.json description must declare {len(EXPECTED_AGENTS)} specialist sub-agents",
            )
            require(
                ref_claim is not None and int(ref_claim.group(1)) == EXPECTED_REF_COUNT,
                f"plugin.json description must declare {EXPECTED_REF_COUNT} progressive-disclosure references",
            )

    version_str = str(plugin.get("version", ""))

    # 2. Skills discovery, frontmatter, sibling reference link checks, and version triangulation
    require(SKILLS_DIR.is_dir(), "skills/ directory is missing")
    disk_skills = set()
    if SKILLS_DIR.is_dir():
        for entry in sorted(SKILLS_DIR.iterdir()):
            if entry.is_dir():
                require(not entry.is_symlink(), f"Skill directory must not be a symlink: {entry.name}")
                skill_md = entry / "SKILL.md"
                require(skill_md.is_file() and not skill_md.is_symlink(), f"Missing SKILL.md in skills/{entry.name}")
                if skill_md.is_file():
                    disk_skills.add(entry.name)
                    fm, body = parse_frontmatter(skill_md)
                    require(
                        re.search(rf"(?m)^name:\s*{re.escape(entry.name)}\s*$", fm) is not None,
                        f"skills/{entry.name}/SKILL.md frontmatter name must match directory '{entry.name}'",
                    )
                    require(
                        re.search(r"(?m)^description:\s*\S", fm) is not None,
                        f"skills/{entry.name}/SKILL.md frontmatter description is required",
                    )
                    require(
                        re.search(rf'(?m)^\s*version:\s*"{re.escape(version_str)}"\s*$', fm) is not None,
                        f"skills/{entry.name}/SKILL.md version must match plugin.json ({version_str})",
                    )
                    if entry.name != "m3":
                        sib_refs = sorted(set(re.findall(r"`(\.\./m3/references/[^`]+\.md)`", body)))
                        require(
                            len(sib_refs) >= 1,
                            f"skills/{entry.name}/SKILL.md should link to at least one ../m3/references/*.md file",
                        )
                        for rel in sib_refs:
                            resolved = (entry / rel).resolve()
                            require(resolved.is_file(), f"Broken reference link in skills/{entry.name}/SKILL.md: {rel}")

    require(
        disk_skills == EXPECTED_SKILLS,
        f"Expected skills {sorted(EXPECTED_SKILLS)}, found {sorted(disk_skills)}",
    )

    # 3. Orchestrator hub checks: references, sub-skill list, sub-agent list, core guardrails
    hub_md = SKILLS_DIR / "m3" / "SKILL.md"
    hub_text = hub_md.read_text(encoding="utf-8") if hub_md.is_file() else ""

    linked_refs = sorted(set(re.findall(r"`(references/[^`]+\.md)`", hub_text)))
    require(
        len(linked_refs) == EXPECTED_REF_COUNT,
        f"skills/m3/SKILL.md must route to all {EXPECTED_REF_COUNT} references (found {len(linked_refs)})",
    )
    for rel in linked_refs:
        ref_path = SKILLS_DIR / "m3" / rel
        require(ref_path.is_file() and not ref_path.is_symlink(), f"Missing or symlinked reference: skills/m3/{rel}")

    disk_refs = sorted(p.name for p in REFS_DIR.glob("*.md")) if REFS_DIR.is_dir() else []
    require(
        len(disk_refs) == EXPECTED_REF_COUNT,
        f"Expected {EXPECTED_REF_COUNT} reference files in skills/m3/references/, found {len(disk_refs)}",
    )

    all_docs = [
        p.read_text(encoding="utf-8")
        for p in [*(SKILLS_DIR.glob("*/SKILL.md")), *(AGENTS_DIR.glob("*.md"))]
    ]
    for ref_name in disk_refs:
        require(any(ref_name in doc for doc in all_docs), f"Orphaned reference file: skills/m3/references/{ref_name}")

    listed_subskills = re.findall(r"^\d+\.\s+\*\*(m3-[a-z0-9-]+)\*\*", hub_text, re.MULTILINE)
    require(
        len(listed_subskills) == len(set(listed_subskills)) and set(listed_subskills) == (EXPECTED_SKILLS - {"m3"}),
        f"skills/m3/SKILL.md Sub-Skills list must match sibling skills: {sorted(EXPECTED_SKILLS - {'m3'})}",
    )

    subagents_section = hub_text.split("## Subagents", 1)[1].split("\n## ", 1)[0] if "## Subagents" in hub_text else ""
    listed_agents = re.findall(r"^- `(m3-[a-z0-9-]+)`\s*$", subagents_section, re.MULTILINE)
    require(
        len(listed_agents) == len(set(listed_agents)) and set(listed_agents) == EXPECTED_AGENTS,
        f"skills/m3/SKILL.md Subagents list must match agents/: {sorted(EXPECTED_AGENTS)}",
    )

    guardrails = [
        "Choose components by purpose and behavior",
        "Do not use color alone",
        "Do not wrap every section or list row in a card",
        "Do not use chips as generic buttons or primary navigation",
        "Accessibility is a release requirement",
        "Self-audit",
    ]
    for phrase in guardrails:
        require(phrase.lower() in hub_text.lower(), f"Core guardrail missing from skills/m3/SKILL.md: {phrase}")

    # 4. Specialist sub-agents: frontmatter, strict file-read-only (no edit_file / write_file), cited refs valid
    require(AGENTS_DIR.is_dir(), "agents/ directory is missing")
    disk_agents = set()
    if AGENTS_DIR.is_dir():
        for agent_file in sorted(AGENTS_DIR.glob("*.md")):
            require(not agent_file.is_symlink(), f"Agent file must not be a symlink: {agent_file.name}")
            disk_agents.add(agent_file.stem)
            fm, body = parse_frontmatter(agent_file)
            require(
                re.search(rf"(?m)^name:\s*{re.escape(agent_file.stem)}\s*$", fm) is not None,
                f"agents/{agent_file.name} name must match filename stem",
            )
            require(
                re.search(r"(?m)^description:\s*\S", fm) is not None,
                f"agents/{agent_file.name} description is required",
            )
            require(
                re.search(r"(?m)^subagent:\s*true\s*$", fm) is not None,
                f"agents/{agent_file.name} must declare subagent: true",
            )
            require(
                re.search(r"(?m)^mainAgent:\s*false\s*$", fm) is not None,
                f"agents/{agent_file.name} must declare mainAgent: false",
            )
            require(
                "edit_file" not in fm and "write_file" not in fm,
                f"agents/{agent_file.name} must stay file-read-only (no edit_file or write_file)",
            )
            cited_refs = sorted(set(re.findall(r"`([a-z0-9-]+\.md)`", body)))
            require(len(cited_refs) >= 1, f"agents/{agent_file.name} should cite at least one M3 reference file")
            for ref_name in cited_refs:
                require(
                    (REFS_DIR / ref_name).is_file(),
                    f"agents/{agent_file.name} cites missing reference file: {ref_name}",
                )

    require(
        disk_agents == EXPECTED_AGENTS,
        f"Expected agents {sorted(EXPECTED_AGENTS)}, found {sorted(disk_agents)}",
    )

    # 5. Scripts directory inventory & Python 3.10 AST compatibility
    require(SCRIPTS_DIR.is_dir(), "scripts/ directory is missing")
    disk_scripts = {p.name for p in SCRIPTS_DIR.iterdir() if p.is_file()} if SCRIPTS_DIR.is_dir() else set()
    require(disk_scripts == EXPECTED_SCRIPTS, f"Expected scripts {sorted(EXPECTED_SCRIPTS)}, found {sorted(disk_scripts)}")
    check_py310_compatibility()

    # 6. Workspace discovery (.agents/skills.json) and rule files (plain Markdown, <= 24 KB)
    skills_json_path = ROOT / ".agents" / "skills.json"
    require(skills_json_path.is_file(), ".agents/skills.json is missing")
    if skills_json_path.is_file():
        try:
            sj = json.loads(skills_json_path.read_text(encoding="utf-8"))
            entries = sj.get("entries", [])
            require(
                isinstance(entries, list) and any(isinstance(e, dict) and e.get("path") == "skills" for e in entries),
                ".agents/skills.json must register {'path': 'skills'}",
            )
        except json.JSONDecodeError as exc:
            require(False, f".agents/skills.json is invalid JSON: {exc}")

    for rule_rel in ("AGENTS.md", "rules/AGENTS.md"):
        rule_path = ROOT / rule_rel
        require(rule_path.is_file() and not rule_path.is_symlink(), f"Rule file missing or symlinked: {rule_rel}")
        if rule_path.is_file():
            raw_bytes = rule_path.read_bytes()
            require(len(raw_bytes) <= 24_000, f"{rule_rel} exceeds 24,000-byte Antigravity rule cap ({len(raw_bytes)} bytes)")
            require(not raw_bytes.startswith(b"---\n"), f"{rule_rel} must be plain Markdown without YAML frontmatter")

    # 7. Repo files, README count sync, version triangulation, pure-ASCII Windows scripts, Bash syntax
    required_repo_files = [
        "README.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "CITATION.cff",
        "SECURITY.md",
        "LICENSE",
        "install.sh",
        "install.ps1",
        "uninstall.sh",
        "uninstall.ps1",
    ]
    for rel in required_repo_files:
        require((ROOT / rel).is_file(), f"Repository file is missing: {rel}")

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
    require(f"{len(EXPECTED_SKILLS)} sub-skills" in readme_text, "README.md must reflect accurate sub-skill count")
    require(f"{len(EXPECTED_AGENTS)} specialist sub-agents" in readme_text, "README.md must reflect accurate sub-agent count")
    require(f"{EXPECTED_REF_COUNT} progressive-disclosure references" in readme_text, "README.md must reflect accurate reference count")

    if version_str:
        install_sh = (ROOT / "install.sh").read_text(encoding="utf-8")
        sh_m = re.search(r'REPO_TAG="\$\{AGY_M3_TAG:-([^}]+)\}"', install_sh)
        require(
            sh_m is not None and sh_m.group(1) == f"v{version_str}",
            f"install.sh default REPO_TAG must match v{version_str}",
        )
        require("antigravity-m3" in install_sh, "install.sh must target ~/.gemini/config/plugins/antigravity-m3")

        install_ps1 = (ROOT / "install.ps1").read_text(encoding="utf-8")
        ps_m = re.search(r"else\s*\{\s*'([^']+)'\s*\}", install_ps1)
        require(
            ps_m is not None and ps_m.group(1) == f"v{version_str}",
            f"install.ps1 default RepoTag must match v{version_str}",
        )
        require("antigravity-m3" in install_ps1, "install.ps1 must target antigravity-m3 plugin directory")

        uninstall_ps1 = (ROOT / "uninstall.ps1").read_text(encoding="utf-8")
        require("ReparsePoint" in uninstall_ps1, "uninstall.ps1 must safely handle ReparsePoint symlinks")

        citation_text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        cit_m = re.search(r"(?m)^version:\s*(\S+)\s*$", citation_text)
        require(cit_m is not None and cit_m.group(1) == version_str, f"CITATION.cff version must match {version_str}")

        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        require(f"## [{version_str}]" in changelog, f"CHANGELOG.md must document release [{version_str}]")

    for win_script in ("install.ps1", "uninstall.ps1", "scripts/agy-m3.cmd"):
        raw = (ROOT / win_script).read_bytes()
        require(all(b < 128 for b in raw), f"Windows script {win_script} must be strictly 7-bit ASCII")

    if shutil.which("bash"):
        for sh_rel in ("install.sh", "uninstall.sh", "scripts/agy-m3"):
            proc = subprocess.run(["bash", "-n", str(ROOT / sh_rel)], capture_output=True, text=True)
            require(proc.returncode == 0, f"bash -n failed on {sh_rel}: {proc.stderr.strip()}")

    # 8. Zero legacy/foreign manifests, zero nested plugin.json, zero symlinks in bundle dirs
    for forbidden in FORBIDDEN_LEGACY_PATHS:
        require(not (ROOT / forbidden).exists(), f"Legacy or foreign path must not exist: {forbidden}")

    nested_manifests = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("plugin.json")
        if p.resolve() != PLUGIN_JSON.resolve() and ".git" not in p.parts
    ]
    require(not nested_manifests, f"Unexpected nested plugin.json files: {nested_manifests}")

    for bundle_dir in ("skills", "agents", "rules", "assets", "scripts"):
        base = ROOT / bundle_dir
        if base.exists():
            for item in base.rglob("*"):
                require(not item.is_symlink(), f"Symlink not allowed inside plugin bundle: {item.relative_to(ROOT)}")

    # 9. Behavioral evaluation cases & golden audit fixtures
    case_files = sorted((ROOT / "tests" / "cases").glob("*.md"))
    require(len(case_files) >= 11, f"Expected at least 11 behavioral evaluation cases, found {len(case_files)}")
    for fx in ("compose_bad", "compose_good", "web_bad", "web_good", "flutter_bad"):
        require((FIXTURES_DIR / fx).is_dir(), f"Missing golden audit fixture directory: tests/fixtures/{fx}")

    # 10. Functional tests on zero-dependency CLI, token engine, HTML preview & static auditor
    run_cli_functional_tests()

    if errors:
        print("Validation failed:")
        for error in errors:
            print(f" - {error}")
        return 1

    print("Antigravity M3 plugin validation passed.")
    print(f" - Plugin: {plugin.get('name')} v{version_str}")
    print(f" - Sub-skills: {len(disk_skills)}")
    print(f" - Specialist sub-agents: {len(disk_agents)}")
    print(f" - Scripts: {len(disk_scripts)}")
    print(f" - Progressive references: {len(disk_refs)}")
    print(f" - Behavioral cases: {len(case_files)}")
    print(" - Golden audit fixtures: 5 suites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
