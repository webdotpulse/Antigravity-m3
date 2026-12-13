#!/usr/bin/env python3
"""Antigravity M3 CLI: doctor, deterministic WCAG contrast, semantic token generation, visual preview, and static M3 audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from m3_audit import audit_path, format_markdown_report, format_sarif  # noqa: E402
from m3_preview import generate_preview_html  # noqa: E402
from m3_tokens import (  # noqa: E402
    SCHEME_VARIANTS,
    build_token_bundle,
    evaluate_contrast,
    format_angular,
    format_compose,
    format_css,
    format_dtcg,
    format_flutter,
    format_tailwind,
)

EXPECTED_SKILL_COUNT = 7
EXPECTED_AGENT_COUNT = 4
EXPECTED_REF_COUNT = 16


def _write_or_print(content: str, out: str | None, summary_msg: str | None = None) -> None:
    if out:
        dest = Path(out)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        if summary_msg:
            print(f"{summary_msg} -> {dest}")
    else:
        sys.stdout.write(content)


def cmd_doctor(as_json: bool) -> int:
    plugin_json = PLUGIN_ROOT / "plugin.json"
    skills_dir = PLUGIN_ROOT / "skills"
    agents_dir = PLUGIN_ROOT / "agents"
    refs_dir = skills_dir / "m3" / "references"
    rules_file = PLUGIN_ROOT / "rules" / "AGENTS.md"

    issues: list[str] = []
    meta: dict[str, object] = {}
    if plugin_json.is_file():
        meta = json.loads(plugin_json.read_text(encoding="utf-8"))
    else:
        issues.append("plugin.json missing")

    skills = sorted(d.name for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()) if skills_dir.is_dir() else []
    agents = sorted(p.stem for p in agents_dir.glob("*.md")) if agents_dir.is_dir() else []
    refs = sorted(p.name for p in refs_dir.glob("*.md")) if refs_dir.is_dir() else []

    if len(skills) != EXPECTED_SKILL_COUNT:
        issues.append(f"Expected {EXPECTED_SKILL_COUNT} skills, found {len(skills)}")
    if len(agents) != EXPECTED_AGENT_COUNT:
        issues.append(f"Expected {EXPECTED_AGENT_COUNT} specialist subagents, found {len(agents)}")
    if len(refs) != EXPECTED_REF_COUNT:
        issues.append(f"Expected {EXPECTED_REF_COUNT} references, found {len(refs)}")
    if not rules_file.is_file():
        issues.append("rules/AGENTS.md missing")
    elif rules_file.stat().st_size > 24_000:
        issues.append("rules/AGENTS.md exceeds 24,000-byte Antigravity cap")

    report = {
        "status": "OK" if not issues else "FAIL",
        "plugin": meta.get("name", "unknown"),
        "version": meta.get("version", "unknown"),
        "plugin_root": str(PLUGIN_ROOT),
        "python": sys.version.split()[0],
        "skills": skills,
        "agents": agents,
        "references": len(refs),
        "issues": issues,
    }
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Antigravity M3 Doctor: {report['status']}")
        print(f"  Plugin     : {report['plugin']} v{report['version']}")
        print(f"  Root       : {report['plugin_root']}")
        print(f"  Python     : {report['python']} (stdlib only)")
        print(f"  Skills     : {len(skills)} ({', '.join(skills)})")
        print(f"  Sub-agents : {len(agents)} ({', '.join(agents)})")
        print(f"  References : {len(refs)}")
        if issues:
            for issue in issues:
                print(f"  [!] {issue}")
    return 0 if not issues else 1


def cmd_contrast(fg: str, bg: str, level: str, as_json: bool) -> int:
    result = evaluate_contrast(fg, bg)
    level_keys = {
        "aa": "aa_normal_text",
        "aa-large": "aa_large_and_ui",
        "aaa": "aaa_normal_text",
    }
    passed = bool(result[level_keys[level]])
    result["gate_level"] = level
    result["gate_passed"] = passed

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        fg_label = result["foreground"]
        if "foreground_composited" in result:
            fg_label += f" (alpha={result['alpha']} -> {result['foreground_composited']})"
        print(f"Contrast ({fg_label} on {result['background']}): {result['ratio']}:1")
        print(f"  AA Normal Text (>= 4.5:1) : {'PASS' if result['aa_normal_text'] else 'FAIL'}")
        print(f"  AA Large / UI  (>= 3.0:1) : {'PASS' if result['aa_large_and_ui'] else 'FAIL'}")
        print(f"  AAA Normal     (>= 7.0:1) : {'PASS' if result['aaa_normal_text'] else 'FAIL'}")
    return 0 if passed else 1


def cmd_tokens(
    seed: str,
    fmt: str,
    contrast: str,
    variant: str,
    secondary: str | None,
    tertiary: str | None,
    error: str | None,
    out: str | None,
) -> int:
    formatters = {
        "css": format_css,
        "compose": format_compose,
        "tailwind": format_tailwind,
        "dtcg": format_dtcg,
        "angular": format_angular,
        "flutter": format_flutter,
    }
    if fmt in formatters:
        content = formatters[fmt](seed, contrast, variant, secondary, tertiary, error)
    else:
        bundle = build_token_bundle(seed, contrast, variant, secondary, tertiary, error)
        content = json.dumps(bundle, indent=2) + "\n"

    _write_or_print(content, out, f"Wrote M3 {fmt} tokens (seed={seed}, variant={variant}, contrast={contrast})")
    return 0


def cmd_preview(
    seed: str,
    variant: str,
    secondary: str | None,
    tertiary: str | None,
    error: str | None,
    out: str | None,
) -> int:
    html_doc = generate_preview_html(seed, variant, secondary, tertiary, error)
    _write_or_print(html_doc, out, f"Wrote M3 visual token specimen (seed={seed}, variant={variant})")
    return 0


def cmd_audit(target: str, fmt: str, as_json: bool, fail_on: str, out: str | None) -> int:
    if as_json:
        fmt = "json"
    result = audit_path(Path(target))

    plugin_version = "2.0.0"
    plugin_json = PLUGIN_ROOT / "plugin.json"
    if plugin_json.is_file():
        try:
            plugin_version = str(json.loads(plugin_json.read_text(encoding="utf-8")).get("version", "2.0.0"))
        except (OSError, json.JSONDecodeError):
            pass

    if fmt == "json":
        content = json.dumps(result, indent=2) + "\n"
        _write_or_print(content, out, "Wrote M3 audit JSON")
    elif fmt == "sarif":
        content = format_sarif(result, tool_version=plugin_version)
        _write_or_print(content, out, "Wrote M3 audit SARIF v2.1.0")
    elif fmt == "md":
        content = format_markdown_report(result)
        _write_or_print(content, out, "Wrote M3 audit Markdown report")
    else:
        summary = result["summary"]
        stack_str = ", ".join(result["detected_stack"]) if result["detected_stack"] else "none detected"
        lines = [
            f"Antigravity M3 Static Audit: {result['target']}",
            f"  Files scanned : {result['scanned_files']}",
            f"  Stack signals : {stack_str}",
            f"  Findings      : {summary['BLOCKER']} BLOCKER, {summary['WARN']} WARN, {summary['INFO']} INFO",
        ]
        for f in result["findings"]:
            lines.append(f"  [{f['severity']}] {f['rule']} {f['file']}:{f['line']} — {f['message']}")
            lines.append(f"           Fix: {f['remediation']}")
        _write_or_print("\n".join(lines) + "\n", out, "Wrote M3 audit report")

    if fail_on == "none":
        return 0
    if fail_on == "warn":
        return 1 if (result["summary"]["BLOCKER"] > 0 or result["summary"]["WARN"] > 0) else 0
    return 1 if result["approval_blocked"] else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agy-m3",
        description="Antigravity M3 zero-dependency CLI (doctor, contrast, tokens, preview, audit).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Verify plugin runtime, manifest, skills, subagents, and references")
    p_doc.add_argument("--json", action="store_true", help="Emit JSON output")

    p_con = sub.add_parser("contrast", help="Compute exact WCAG 2.2 luminance contrast for an M3 color pair")
    p_con.add_argument("--fg", required=True, help="Foreground color (#HEX, rgb/rgba, hsl/hsla, oklch, named, or 0xAARRGGBB)")
    p_con.add_argument("--bg", required=True, help="Background color (#HEX, rgb/rgba, hsl/hsla, oklch, named, or 0xAARRGGBB)")
    p_con.add_argument("--level", choices=("aa", "aa-large", "aaa"), default="aa", help="Exit-code gate level (default: aa)")
    p_con.add_argument("--json", action="store_true", help="Emit JSON output")

    p_tok = sub.add_parser("tokens", help="Generate contrast-verified Material Design 3 semantic tokens")
    p_tok.add_argument("--seed", required=True, help="Brand seed color (e.g. #6750A4)")
    p_tok.add_argument(
        "--format",
        choices=("css", "compose", "json", "dtcg", "tailwind", "angular", "flutter"),
        default="css",
        help="Output format",
    )
    p_tok.add_argument("--contrast", choices=("standard", "medium", "high"), default="standard", help="Contrast tier")
    p_tok.add_argument("--variant", choices=SCHEME_VARIANTS, default="tonal-spot", help="Dynamic scheme variant")
    p_tok.add_argument("--secondary", default=None, help="Optional custom secondary brand color")
    p_tok.add_argument("--tertiary", default=None, help="Optional custom tertiary brand color")
    p_tok.add_argument("--error", default=None, help="Optional custom error semantic color")
    p_tok.add_argument("--out", default=None, help="Optional output file path")

    p_prev = sub.add_parser("preview", help="Generate a standalone offline HTML visual specimen for an M3 token system")
    p_prev.add_argument("--seed", required=True, help="Brand seed color (e.g. #006874)")
    p_prev.add_argument("--variant", choices=SCHEME_VARIANTS, default="tonal-spot", help="Dynamic scheme variant")
    p_prev.add_argument("--secondary", default=None, help="Optional custom secondary brand color")
    p_prev.add_argument("--tertiary", default=None, help="Optional custom tertiary brand color")
    p_prev.add_argument("--error", default=None, help="Optional custom error semantic color")
    p_prev.add_argument("--out", default=None, help="Output HTML file path (writes stdout if omitted)")

    p_aud = sub.add_parser("audit", help="Run static M3 codebase audit across Compose, Wear OS, Web, Angular, and Flutter")
    p_aud.add_argument("target", nargs="?", default=".", help="Directory or file to scan")
    p_aud.add_argument("--format", choices=("text", "json", "sarif", "md"), default="text", help="Report output format")
    p_aud.add_argument("--json", action="store_true", help="Shorthand for --format json")
    p_aud.add_argument("--fail-on", choices=("blocker", "warn", "none"), default="blocker", help="Non-zero exit threshold")
    p_aud.add_argument("--out", default=None, help="Optional output file path")

    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            return cmd_doctor(args.json)
        if args.command == "contrast":
            return cmd_contrast(args.fg, args.bg, args.level, args.json)
        if args.command == "tokens":
            return cmd_tokens(
                args.seed,
                args.format,
                args.contrast,
                args.variant,
                args.secondary,
                args.tertiary,
                args.error,
                args.out,
            )
        if args.command == "preview":
            return cmd_preview(args.seed, args.variant, args.secondary, args.tertiary, args.error, args.out)
        if args.command == "audit":
            return cmd_audit(args.target, args.format, args.json, args.fail_on, args.out)
        return 2
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
