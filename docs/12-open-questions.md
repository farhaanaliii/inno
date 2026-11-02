# Open Questions

Unresolved design decisions, for discussion before implementation. Nothing here
is decided until it's written down as decided.

## 1. PyPI package name

Proposal: distribution `inno-setup`, import name `inno`. Needs a PyPI
availability check — `inno` may be taken. Alternatives: `pyinno`, `inno-sdk`.
The import name should stay `inno` regardless (short, matches the API).

## 2. Toolchain wheel versioning

Proposal: toolchain wheels track upstream (`7.1.1`, `7.1.1.post1` for repacks),
driver declares a compatible range. Alternative: driver pins an exact toolchain
version per release. Pinning is simpler to reason about; ranging is friendlier
to security updates. Which do we want?

## 3. Which Inno editions to bundle

Proposal: both `win32` and `win-amd64` wheels, defaulting to the 64-bit edition
on x64 hosts. The 32-bit edition still matters for x86 hosts and for
`SetupArchitecture` edge cases. Is shipping both worth the maintenance, or
should v1 ship `win-amd64` only?

## 4. v0.1 section scope

Proposal: full model coverage for `[Setup]`, `[Files]`, `[Dirs]`, `[Icons]`,
`[Tasks]`, `[Components]`, `[Types]`, `[Languages]`, `[Run]`, `[Registry]`,
`[INI]`, `[Code]`, defines — with `[Messages]`, `[CustomMessages]`,
`[InstallDelete]`, `[UninstallDelete]`, `[UninstallRun]` following in v0.2.
Counter-proposal: model everything in v0.1 and slip the date. Where's the line?

## 5. Pascal generation DSLs

Proposal: ship three small generators in v0.1 (`previous_version_check`,
`registry_helpers`, `wizard_page`) with raw Pascal as the primary interface.
Which patterns deserve generators first, and is there any appetite for a bigger
Pascal-building DSL — or is raw-plus-snippets the permanent shape?

## 6. `.iss` import

Proposal: no importer in v0.1; pass-through compilation only. An approximate
section-level importer (sections + entries, `[Code]` as opaque blob, using the
KleinerHacker IntelliJ grammar as reference) is a v0.2 candidate. Is
approximate import valuable enough to prioritize, or is generation the whole
story?

## 7. Wine backend

Proposal: v1 documents the Wine/Docker recipe and validates it in CI; the SDK
exposes the hooks (custom `iscc_path`, env, working dir) but has no built-in
`wine` backend. Alternative: a first-class Wine backend in v0.1. How much do we
invest in the Linux/macOS compile path now?

## 8. The actual ViDownloader script

The worked example in `11-vidownloader.md` was reconstructed from the feature
description. Paste the real `.iss` so the design can be validated against it
line-for-line before implementation starts.

## 9. Async API shape

Proposal: `compile_async` via `asyncio.to_thread` — same code path, no
duplication. Any need for true async process management (streaming output,
progress callbacks) in v0.1, or is await-the-result enough?

## 10. Repo and org placement

The repo currently lives at `muse-agent/inno` on git.ftoolz.org. Keep it there,
or move it under a different org/account for a public open-source project?
