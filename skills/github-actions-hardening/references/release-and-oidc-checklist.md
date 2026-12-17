# Release and OIDC checklist

Use this checklist when designing or auditing workflows that mint OIDC tokens, publish packages,
or attach release artifacts and attestations.

## Zero cache on privileged or OIDC jobs

Any job holding `id-token: write`, `contents: write`, or `attestations: write` must omit upstream
cache steps (`actions/cache`, language-specific cache actions) and disable built-in caches
(`package-manager-cache: false` on `actions/setup-node`). A poisoned branch cache can alter build
outputs right before signing or publishing.

Rebuild cleanly with locked dependencies (`--locked` / `--frozen-lockfile`) and verify artifact
checksums before exchanging an OIDC token or exposing publish credentials.

## Tag ancestry and draft-then-promote releases

1. **Verify the tag object and ancestry:** Confirm the ref is an annotated tag (`[ "$(git cat-file -t "$TAG")" = "tag" ]`)
   whose commit is an ancestor of the integration branch before publishing.
2. **Build deterministically:** Export `SOURCE_DATE_EPOCH` from the tagged commit timestamp where
   build tools support reproducible timestamps.
3. **Upload to a draft release first:** Upload all target archives, `SHA256SUMS.txt`, and SBOM
   attestations to a **draft** GitHub Release.
4. **Verify before promoting:** Download from the draft release, verify `SHA256SUMS.txt` and
   attestations (`gh attestation verify`), run a smoke check on the packaged artifact, and only then
   promote the draft to published.

## Workflow audit checklist

- [ ] Top-level `permissions: {}` declared; every job defines the minimal required scope.
- [ ] Every `uses:` pins a full 40-char commit SHA (`# vX.Y.Z`); containers pin `@sha256:`.
- [ ] `actions/checkout` sets `persist-credentials: false` unless pushing.
- [ ] Zero `${{ github.event.* }}` / `${{ inputs.* }}` interpolation inside `run:`.
- [ ] No `pull_request_target` checkout of untrusted PR head refs.
- [ ] Release/publish jobs require `github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')`.
- [ ] OIDC/publish/release jobs disable all build and package-manager caches.
- [ ] Every job sets `timeout-minutes`; tag releases use `cancel-in-progress: false`.
- [ ] `actionlint` and `zizmor --min-severity medium` pass with zero medium+ findings.
