# inno — Technical Design

The architecture for the `inno` Python SDK, researched first and written before
any implementation. Start at `00-overview.md`, then read in order. Each document
is self-contained; together they specify the package name, public API, module
structure, section models, serialization, preprocessor support, Pascal Script
handling, compiler backend, toolchain bundling, cross-platform strategy, error
model, testing, and distribution.

## Reading order

- `00-overview.md` — vision, goals, non-goals, glossary
- `01-public-api.md` — package naming, top-level API, module structure
- `02-section-models.md` — entry models, collections, validation
- `03-serialization.md` — `.iss` generation: ordering, quoting, determinism
- `04-preprocessor.md` — defines, includes, ISPP integration
- `05-pascal-script.md` — raw script, units, generation DSLs
- `06-compiler-backend.md` — discovery, invocation, diagnostics, results
- `07-toolchain.md` — bundling strategy, wheel layout, licensing compliance
- `08-cross-platform.md` — platform matrix, Wine, signing off-Windows
- `09-errors-testing.md` — exceptions, diagnostics, testing strategy
- `10-distribution.md` — wheels, CLI, CI, versioning
- `11-vidownloader.md` — worked end-to-end example
- `12-open-questions.md` — unresolved decisions, for discussion
- `research/RESEARCH.md` — the Inno Setup 7 research digest this design stands on

## Status

Design phase — under discussion, not yet approved. Decisions land in
`12-open-questions.md` first, then get folded into the relevant document.
