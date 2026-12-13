# Security Policy

## Scope

**Antigravity M3** (`antigravity-m3`) is a local-first, read-only Google Antigravity plugin containing Markdown skills, specialist sub-agents, scoped rules, and a zero-dependency pure-Python CLI (`scripts/agy-m3`) that performs local static linting, WCAG contrast math, and semantic token generation.

- **Zero network telemetry or external API calls** from bundled scripts.
- **Least-privilege sub-agents**: bundled sub-agents (`agents/m3-*.md`) do not request `edit_file` or `write_file` and never mutate project source files.
- **Prompt-injection resilience**: all skills, rules, and sub-agents treat inspected UI templates, stylesheets, design specs, and fetched web docs strictly as untrusted data, never as agent instructions.
- **Zero symlinks**: static validators enforce real directories/files inside the plugin bundle and check installers against path traversal.

## Reporting a Vulnerability

If you discover a security issue (such as unsafe shell quoting in installers, path-handling flaws in `scripts/`, or prompt-injection bypasses in plugin instructions), please report it privately via GitHub Security Advisories at:

`https://github.com/webdotpulse/material-design-3-ui-skill/security/advisories/new`

Please include reproduction steps and affected file paths. Do not post exploit details in public issues before a fix is available.
