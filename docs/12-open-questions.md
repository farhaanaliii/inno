# Open Questions

Decided items are marked and folded into the relevant doc; what remains is
genuinely open.

## Decided

- **PyPI package name:** `inno` (verified available). Import name `inno`.
- **Toolchain editions:** both `win32` and `win-amd64` wheels ship.
- **v0.1.0 scope:** everything — full section coverage in v0.1.0. Version is
  frozen at 0.1.0; no bumps without explicit approval.
- **Pascal DSLs:** no broad DSL set. Raw `add_pascal()` is the primary
  interface; only the small generators the reference scripts prove necessary.
- **ViDownloader reference:** the real `installer.iss.template` was provided
  and `11-vidownloader.md` is validated against it line-for-line.
- **CI:** tests run on push and pull request; releases build on tag push
  (`v*`). GitHub Actions (`.github/workflows/`), not Forgejo. Research docs
  stay out of git (`docs/research/` is gitignored).
- **Toolchain versioning:** driver pins an exact toolchain version per release.
- **`.iss` import:** in v0.1.0 — approximate section-level importer ships in
  the first release, not deferred.
- **Async:** no async API in v0.1 — sync only, build scripts don't need more.
- **Repo placement:** stays at `muse-agent/inno` for now.

## Still open

None. All design questions are resolved.
