# Neotales Agent Skills (`dotagent`)

Public, original [Agent Skills](https://agentskills.io/) maintained by Neotales under the
[MIT License](LICENSE).

## Included skills

| Skill                                                                  | Focus                                                                         |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| [`desktop-ui-design`](skills/desktop-ui-design/SKILL.md)               | Native desktop UI ergonomics, tactile controls, surface depth, and a11y       |
| [`github-actions-hardening`](skills/github-actions-hardening/SKILL.md) | SHA pinning, minimal permissions, OIDC isolation, and injection-safe CI       |
| [`svelte-shadcn-ui`](skills/svelte-shadcn-ui/SKILL.md)                 | SvelteKit, Tailwind v4, `shadcn-svelte`, OKLCH palettes, and WCAG AA contrast |
| [`rust-cli-ergonomics`](skills/rust-cli-ergonomics/SKILL.md)           | Rust 2024 CLI architecture, structured output, strict lints, and releases     |
| [`markdown-kb-search`](skills/markdown-kb-search/SKILL.md)             | Progressive-disclosure Markdown knowledge search with `vaelgnosis`            |

## Installation

Install with the Agent Skills CLI:

```bash
npx skills add neotales/dotagent
```

Or clone and symlink individual skill directories into your user or project skills directory:

```bash
git clone https://github.com/neotales/dotagent.git
ln -s "$PWD/dotagent/skills/"* ~/.agents/skills/
# Or per-project:
mkdir -p .agents/skills && ln -s /path/to/dotagent/skills/* .agents/skills/
```

Link individual skill folders rather than replacing `~/.agents/skills` wholesale so existing
skills from other sources are preserved.

## Provenance and security guarantees

- **100% Neotales-authored:** Every skill in `skills/` is original Neotales work licensed under MIT.
  No third-party or unlicensed skills are redistributed here.
- **Plain Markdown only:** `skills/` contains only Markdown (`SKILL.md` and `references/*.md`).
  Executable files (`chmod +x`) and script extensions (`.sh`, `.py`, `.js`, `.ts`, `.ps1`) are
  rejected by CI.
- **Validated on every change:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs
  [`eng/validate-skills.py`](eng/validate-skills.py) with Python 3 stdlib only.

## Verification

```bash
python3 eng/validate-skills.py
```
