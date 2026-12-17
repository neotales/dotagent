---
name: rust-cli-ergonomics
description: >-
  Design, test, and package ergonomic Rust CLI tools and workspaces. Use when creating Rust
  workspaces, designing CLI flags and structured output, enforcing clippy/cargo-deny gates, or
  configuring reproducible tag-built binary releases.
---

# Rust CLI Ergonomics

Keep domain logic testable in a pure library crate, keep the CLI binary thin, return structured
errors and machine-readable output, and verify releases deterministically from annotated tags.

For `Cargo.toml` lint tables, target triples, and release verification steps, see
[Workspace and release checklist](references/workspace-and-releases.md).

## Toolchain and workspace split

- **Pin the floor explicitly:** Target Rust **`1.100`** (`edition = "2024"`,
  `rust-version = "1.100"`, `resolver = "3"`, `rust-toolchain.toml` with `channel = "1.100.0"`).
- **Split library core from thin CLI:**
  - `crates/<core>/` owns domain types, parsing, validation, state transitions, and typed errors.
    Keep it free of CLI arg parsing, `println!`, and process exit calls.
  - `apps/<cli>/` (or the binary crate) handles CLI flags, environment/config resolution once at
    startup, signal/cancellation wiring, and rendering output.
- **No logging in library crates:** Libraries return `Result<T, E>` with `Error::source` chains,
  not `println!` or ad-hoc logger side effects that hijack the caller's stdout/stderr contract.

## Signatures, defaults, and errors

- **Keep option counts low:** Group related settings into a typed config struct implementing
  `Default` rather than exposing long positional parameter lists.
- **Errors carry both code and cause:** Use typed error enums (stable programmatic variants/codes)
  that preserve the underlying `source` and format actionable human messages.
- **Validate at trust boundaries:** Parse untrusted files, CLI args, and JSON into validated
  domain types once at the boundary; avoid re-validating trusted internal invariants.
- **Own cleanup structurally:** Rely on RAII (`Drop`), explicit cancellation/shutdown handles, and
  bounded buffers/timeouts so error paths never leak temp files, locks, or child processes.

## Machine-readable CLI output

- **Support `--format md|json` (or `--format json`):** Emit stable, schema-versioned JSON on
  `stdout` when `--format json` is requested so scripts and agents never scrape prose tables.
- **Separate streams:** Write primary output (`json` or `md`) strictly to `stdout`; write
  progress, warnings, and error diagnostics to `stderr`.
- **Deterministic exit codes:** `0` on success, non-zero on failure; distinguish usage/validation
  failures from runtime/I/O failures where callers act on the difference.

## Quality and testing gates

- Run formatting, strict lints, tests, and supply-chain checks before committing:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace --locked
cargo deny --locked check
cargo audit --deny yanked
```

- **Integration tests first:** Test through the public library API and compiled CLI binary. Only
  write unit tests for private branching helpers, expensive fixture edge cases, or exact
  parsers/codecs/bounds checks.
- **Never pass vacuously:** If a test requires a capability or fixture that is absent, fail loudly
  rather than silently skipping and reporting green. Budget per-test timeouts against the sum of
  real work the test performs.
