# Contributing to Antigravity M3

Thanks for helping improve **Antigravity M3** (`antigravity-m3`), the native Google Antigravity plugin for Material Design 3 (M3), Material You, and optional Material 3 Expressive interfaces.

Contributions are welcome when they improve accuracy, component coverage, accessibility, adaptive behavior, implementation guidance, or native Antigravity plugin quality.

## Before contributing

Please keep these principles in mind:

1. **Official guidance wins.** Prefer current Material Design 3 (`m3.material.io`) and Android (`developer.android.com`) documentation over screenshots, blog interpretations, or remembered Material 2 behavior.
2. **Separate design guidance from API availability.** A valid M3 pattern may exist before a stable implementation API exists on every platform.
3. **Semantics before aesthetics.** Rules should explain why and when a component or token is used—not merely how it looks.
4. **Accessibility is not optional.** Do not weaken accessibility requirements for visual consistency.
5. **Avoid product-specific rules.** Keep skills, references, and sub-agents reusable across products.
6. **Keep M3 Expressive intentional.** Expressive treatment must improve hierarchy, usability, recognition, or emotional clarity rather than add noise.

## Good contributions

- Correcting an inaccurate Material 3 rule or updating guidance after an official M3 spec change
- Improving component-selection, adaptive layout, accessibility, token, or handoff guidance
- Adding useful anti-patterns or behavioral test cases under `tests/cases/`
- Refining sub-skill routing (`skills/m3*/SKILL.md`) or specialist sub-agent workflows (`agents/m3-*.md`)
- Improving Antigravity plugin validation checks (`tests/validate_plugin.py`)

## Development workflow

1. Fork the repository and create a focused branch (e.g., `git checkout -b docs/improve-navigation-guidance`).
2. Keep shared M3 reference content in `skills/m3/references/` (single source of truth) rather than duplicating it across sibling skills.
3. Keep `plugin.json` compliant with Google Antigravity's supported top-level fields and keep versions synchronized across `plugin.json`, `CITATION.cff`, `skills/*/SKILL.md`, `install.sh`, `install.ps1`, and `CHANGELOG.md`.
4. Run all local validation gates:

```bash
python3 tests/validate_plugin.py
./scripts/agy-m3 doctor
agy plugin validate .
bash -n install.sh uninstall.sh scripts/agy-m3
```

5. Open a pull request using the repository template.

## Editing skills, rules, and sub-agents

- Preserve valid YAML frontmatter on every `skills/*/SKILL.md` and `agents/m3-*.md`.
- Keep `rules/AGENTS.md` and root `AGENTS.md` plain Markdown (no YAML frontmatter) and well below Antigravity's 24,000-byte per-file rule cap.
- Keep `agents/m3-*.md` least-privilege (file-read-only: no `edit_file` or `write_file`; `run_command` is strictly for deterministic `agy-m3` CLI execution).
- Keep `install.ps1`, `uninstall.ps1`, and `scripts/agy-m3.cmd` strictly 7-bit ASCII for Windows PowerShell 5.1 / cmd.exe compatibility.
- Use clear imperative language (`MUST`, `MUST NOT`, `SHOULD`, `MAY` only when rule strength matters) and prefer semantic M3 token names over raw literals.

## Source quality

Preferred sources, in order:

1. [Material Design 3](https://m3.material.io/)
2. [Android Developers](https://developer.android.com/)
3. [Google Design](https://design.google/)
4. Official framework/library release notes

## Reporting incorrect guidance

If you find a rule that conflicts with current official Material guidance, open a **Material guidance correction** issue and include the official source. Correctness issues are high priority.

## License

By contributing, you agree that your contributions will be licensed under the repository's [MIT License](LICENSE).
