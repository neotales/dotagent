# Workspace and release checklist

## Workspace manifest baseline

```toml
[workspace]
resolver = "3"
members = ["crates/*", "apps/*"]

[workspace.package]
edition = "2024"
rust-version = "1.100"
license = "MIT"

[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
all = "warn"
pedantic = "warn"
```

Keep `[profile.dev] debug = "line-tables-only"` and `[profile.dev.package."*"] debug = 0` for
fast local/CI feedback, reserving fat LTO for `[profile.release]`. Never put `[env]` inside
`rust-toolchain.toml`.

## Target matrix and artifact naming

Use consistent OS and architecture labels across release assets, installers, and download pages:

| OS      | Label   | Rust target (glibc / MSVC / Apple) | Rust target (musl)               |
| ------- | ------- | ---------------------------------- | -------------------------------- |
| Linux   | `amd64` | `x86_64-unknown-linux-gnu`         | `x86_64-unknown-linux-musl`      |
| Linux   | `arm64` | `aarch64-unknown-linux-gnu`        | `aarch64-unknown-linux-musl`     |
| Linux   | `arm32` | `armv7-unknown-linux-gnueabihf`    | `armv7-unknown-linux-musleabihf` |
| macOS   | `amd64` | `x86_64-apple-darwin`              | —                                |
| macOS   | `arm64` | `aarch64-apple-darwin`             | —                                |
| Windows | `amd64` | `x86_64-pc-windows-msvc`           | —                                |
| Windows | `arm64` | `aarch64-pc-windows-msvc`          | —                                |

Name downloadable archives `<binary>-<version>-<os>-<arch>[-<libc>].<ext>` (`.tar.gz` on Unix,
`.zip` on Windows). Include `glibc` or `musl` on Linux even when only one variant ships.

## Reproducible tag releases and install paths

1. **Build from an annotated `v*` tag** whose commit is an ancestor of `dev`. Export
   `SOURCE_DATE_EPOCH` from the tagged commit timestamp.
2. **Ship checksums and verify archives:** Publish `SHA256SUMS.txt` alongside all archives.
   Installers (`install.sh` / `install.ps1`) must download over HTTPS only, verify SHA-256 **before**
   extracting, reject archive path-traversal entries (`..` or absolute paths), and run
   `Unblock-File` on Windows only after checksum verification.
3. **Smoke-test the packaged binary** (`--version` plus one real operation against a fixture) on
   each target before promoting a draft release.
4. **Install into shared user `bin`:** Respect `<APP>_INSTALL_DIR` > `XDG_BIN_HOME` > platform
   default (`~/.local/bin` on Linux/macOS, `%LOCALAPPDATA%\Programs\bin` on Windows). Never
   invent per-app `~/.<app>/bin` directories.
