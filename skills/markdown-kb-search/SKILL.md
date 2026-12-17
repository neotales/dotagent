---
name: markdown-kb-search
description: >-
  Search and read Markdown knowledge bases using progressive disclosure with vaelgnosis. Use when
  querying documentation corpora, runbooks, architecture notes, or large Markdown trees so only
  relevant sections enter context and every claim cites exact file:start-end lines.
---

# Progressive-Disclosure Markdown Search (`vaelgnosis`)

Avoid dumping whole Markdown directories or multi-hundred-line documents into context. Discover
candidate sections under a tight token budget, pull only the matching section or line range, and
verify exact line ranges before citing or editing.

## Three-step workflow

### 1. Search within a token budget

Start with a bounded Markdown query via `vaelgnosis`:

```bash
vaelgnosis search "<query>" --format md --max-tokens 1200
```

- Pick concise, specific terms (symbol names, error messages, protocol or config keys) rather than
  broad natural-language questions.
- Adjust `--max-tokens` down (e.g., `600`–`1500`) for initial triage so the result list shows
  ranked document paths and section headings without overflowing context.
- `--scope` defaults to `public`; pass `--scope internal` or `--scope all` only when authorized
  for the target corpus.

### 2. Fetch only the relevant section or line window

Once `vaelgnosis search` identifies the target document and section, retrieve just that section
or line slice:

```bash
vaelgnosis get <doc> --section "<section-heading>"
vaelgnosis get <doc> --lines 40..85
```

- Read only the section or `--lines <start..end>` range needed to answer the question or plan the
  edit.
- Fetch a second section only when cross-references or preconditions point directly to it.

### 3. Verify and cite exact `file:start-end` lines

Before summarizing behavior, quoting defaults, or modifying a file:

- Confirm the exact line range via `vaelgnosis get <doc> --lines <start..end>` or a bounded disk
  read when preparing an edit.
- Cite findings with explicit `file:start-end` references (for example, `docs/auth.md:42-68`) so
  both humans and downstream agents can jump straight to the source of truth without re-searching.

## Rules and fallback

- **Never extrapolate from snippets alone.** A search snippet proves a term appears, not the full
  condition, exception list, or version constraint around it — always run
  `vaelgnosis get <doc> --section` (or `--lines <start..end>`) before acting on a hit.
- **Keep full-file reads as a last resort.** Only read an entire file when it is short or when
  modifying global structure/frontmatter across sections.
- **Fallback when `vaelgnosis` is not installed:** Preserve the exact same progressive-disclosure
  discipline using `rg -n "<pattern>" <kb-dir>` to locate matching headings and line numbers,
  followed by bounded line-range reads around the matched section.
