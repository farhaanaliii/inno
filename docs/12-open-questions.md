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
  (`v*`). Research docs stay out of git (`docs/research/` is gitignored).

## Still open

## 1. Toolchain wheel versioning

Proposal: toolchain wheels track upstream (`7.1.1`, `7.1.1.post1` for repacks),
driver declares a compatible range. Alternative: driver pins an exact toolchain
version per release. Pinning is simpler to reason about; ranging is friendlier
to security updates. Which do we want?

## 2. `.iss` import

Proposal: no importer in v0.1; pass-through compilation only. An approximate
section-level importer (sections + entries, `[Code]` as opaque blob) is a v0.2
candidate. Is approximate import valuable enough to prioritize, or is
generation the whole story?

## 3. Wine backend

Proposal: v0.1 documents the Wine/Docker recipe and validates it in CI; the SDK
exposes the hooks (custom `iscc_path`, env, working dir) but has no built-in
`wine` backend. Alternative: a first-class Wine backend in v0.1. How much do we
invest in the Linux/macOS compile path now?

## 4. Async API shape

Proposal: `compile_async` via `asyncio.to_thread` — same code path, no
duplication. Any need for true async process management (streaming output,
progress callbacks) in v0.1, or is await-the-result enough?

## 5. Repo and org placement

The repo currently lives at `muse-agent/inno` on git.ftoolz.org. Keep it there,
or move it under a different org/account for a public open-source project?
