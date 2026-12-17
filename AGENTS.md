# Repository guidelines

`dotagent` is the public Neotales Agent Skills repository. Integration happens on `dev` (`main` and
`master` do not exist).

## Skill authoring rules

1. **Original Neotales content only.** Never copy third-party skills or non-public material into
   this repository.
2. **Valid frontmatter.** Each skill lives at `skills/<name>/SKILL.md` with YAML frontmatter where:
   - `name` exactly matches `<name>` (lowercase kebab-case: `^[a-z0-9]+(?:-[a-z0-9]+)*$`).
   - `description` is non-empty and states both **what** the skill does and **when** to use it.
3. **Progressive disclosure.** Keep `SKILL.md` lean and actionable; move detailed API tables,
   checklists, or toolkit-specific notes into `skills/<name>/references/*.md`.
4. **Zero executables under `skills/`.** Skills must be plain Markdown (`SKILL.md` and
   `references/`). Never add executable bits (`chmod +x`) or `.sh`, `.py`, `.js`, `.ts`, or `.ps1`
   files inside `skills/`.
5. **Valid relative links.** Every relative Markdown link inside `skills/` must resolve to an
   existing file inside the repository.
6. **Zero internal leaks.** Never include private hostnames, RFC 1918 private IPv4 addresses,
   internal filesystem paths, age keys/endpoints, or private project identifiers.

## Verification

Run the stdlib-only validator before committing:

```bash
python3 eng/validate-skills.py
```
