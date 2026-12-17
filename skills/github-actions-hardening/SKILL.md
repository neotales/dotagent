---
name: github-actions-hardening
description: >-
  Harden GitHub Actions workflows against supply-chain tampering, script injection, and token
  over-privilege. Use when creating, reviewing, or auditing CI, release, OIDC publish, or
  deployment workflows.
---

# GitHub Actions Hardening

Default `GITHUB_TOKEN` permissions, unpinned action tags, expression interpolation inside `run:`,
and cached OIDC publish jobs let PRs or replayable dispatches tamper with releases and credentials.

For release gating, OIDC publishing, and SBOM attestations, see
[Release and OIDC checklist](references/release-and-oidc-checklist.md).

## Minimal permissions and checkout

- Declare `permissions: {}` at the workflow root so no job inherits implicit write scopes.
- Grant the smallest scope needed on each individual job (typically `permissions: { contents: read }`).
  Isolate `id-token: write`, `contents: write`, `attestations: write`, or `packages: write` to the
  single publish or release job that uses them.
- Set `persist-credentials: false` on `actions/checkout` unless a step intentionally pushes commits
  or tags.

## Full 40-char SHA pinning

- Pin every third-party action and reusable workflow to a full 40-character commit SHA with a
  trailing version comment for human readability:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
  with:
    persist-credentials: false
```

- Pin container images by `@sha256:<digest>`, never floating tags such as `:latest`.
- Enforce pinning and workflow lints in CI with `actionlint` and `zizmor --min-severity medium`.

## Prevent script injection in `run:`

Never interpolate untrusted `${{ ... }}` expressions directly inside `run:` shell or script blocks
(`github.event.pull_request.title`, `github.event.issue.body`, `github.head_ref`, `inputs.*`, or
commit messages). Bind values through `env:` and double-quote the variable in shell commands:

```yaml
env:
  PKG_INPUT: ${{ inputs.package }}
  TEST_FILTER: ${{ inputs.test_filter }}
steps:
  - name: Run targeted tests
    shell: bash
    run: |
      args=(--locked)
      if [ -n "$PKG_INPUT" ]; then args+=(-p "$PKG_INPUT"); fi
      if [ -n "$TEST_FILTER" ]; then args+=(-- "$TEST_FILTER"); fi
      cargo test "${args[@]}"
```

## Untrusted PRs and tag-push guards

- **Never check out untrusted PR head code under `pull_request_target`.** That trigger runs with
  base-branch secrets and write tokens; checking out the PR head gives fork code direct access.
- **Require both event and ref on release/publish jobs:** `startsWith(github.ref, 'refs/tags/v')`
  alone can be triggered via `workflow_dispatch` on a tag or confused across events. Always gate
  with:

```yaml
if: github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')
```

## Resource hygiene and runner safety

- Set explicit `timeout-minutes` on every job (`<= 10` for PR/CI checks, `<= 15` for multi-target
  release builds) instead of inheriting the 360-minute default.
- Set `concurrency` to cancel stale branch/PR runs, while never cancelling in-progress tag
  releases:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ !startsWith(github.ref, 'refs/tags/v') }}
```

- Add egress auditing/blocking (such as `step-security/harden-runner`) on publish, release, and
  deployment jobs.
- Never enable `set -x`, `env`, or `printenv` on steps holding secrets or OIDC tokens, and never
  upload `.env` or credential files in failure artifacts.
