# inno — Design Overview

## Vision

`inno` is a comprehensive, cross-platform Python SDK for Inno Setup 7. A developer
installs the package, imports it, and defines complete Windows installers with
Python classes — then generates valid `.iss` scripts and compiles them through a
bundled Inno Setup toolchain. No manual Inno Setup download, no hand-written
Pascal-flavored configuration, no fighting the abstraction for advanced features.

This is not a wrapper around `ISCC.exe` that shells out strings, and it is not a
reimplementation of the Inno Setup compiler. The compiler (`ISCC.exe` /
`ISCmplr.dll`, the `Setup.e32` stub, the RemObjects Pascal Script engine) stays
exactly what it is: the battle-tested, 25-year-old toolchain. The SDK owns
everything around it — the Python object model, script generation, toolchain
delivery, compiler invocation, and diagnostics.

## Goals

- A Python-native, object-oriented API covering every major Inno Setup section,
  with strong typing, enums for constrained values, dataclasses for entries,
  and explicit fail-fast validation.
- Predictable `.iss` generation: correct quoting and escaping, stable section
  ordering, readable output, deterministic bytes for reproducible builds.
- A dedicated compiler backend: toolchain discovery, invocation, timeouts,
  cancellation, structured diagnostics, and build results — sync and async.
- A bundled-toolchain experience: platform wheels ship the official Inno Setup
  binaries (unmodified, with `license.txt`), so compiling works out of the box
  on Windows with no manual setup and no silent runtime downloads.
- Full-power escape hatches: raw Pascal Script and raw `.iss` passthrough are
  always available. Anything Inno Setup can do remains reachable.
- A consistent Python API across platforms: authoring, generation, and
  validation work everywhere; compilation works wherever a toolchain can run.

## Non-goals

- Reimplementing `ISCC.exe`, `ISCmplr.dll`, or the `Setup.e32` runtime stub.
  (A from-scratch engine is a man-years project; every serious project still
  shells out to `ISCC.exe`. The SDK embraces that.)
- Executing Python callbacks inside the compiled installer. There is no runtime
  bridge; build-time Python and install-time Pascal Script are strictly separated.
- Lossless `.iss`-to-Python round-trip parsing. Generation plus pass-through
  compilation of arbitrary scripts; approximate section-level import at most.
- Silent background toolchain downloads.

## Glossary

- **ISCC** — the Inno Setup command-line compiler (`ISCC.exe`), a thin console
  front-end over `ISCmplr.dll`.
- **ISCmplr / ISPP** — the compiler and the Inno Setup Preprocessor, shipped as
  DLLs beside `ISCC.exe`.
- **Stub** — the precompiled `Setup.e32` (+ `SetupLdr.e32`) PE that the compiler
  concatenates with the compressed payload to produce `setup.exe`.
- **[Code]** — the Pascal Script section, compiled to bytecode at compile time
  and executed at install time.
- **Build-time** — everything Python does: modeling, generating, compiling.
- **Install-time** — everything the produced `setup.exe` does on the end user's
  machine, including Pascal Script event functions.
- **Toolchain wheel** — a platform-specific wheel (`inno-toolchain-win-amd64`)
  embedding the official Inno Setup binaries.

## Document map

| Doc | Covers |
|---|---|
| `00-overview.md` | This file: vision, goals, glossary |
| `01-public-api.md` | Package naming, top-level API, module structure |
| `02-section-models.md` | Section entry models, collections, validation |
| `03-serialization.md` | `.iss` generation: ordering, quoting, determinism |
| `04-preprocessor.md` | Defines, includes, ISPP integration |
| `05-pascal-script.md` | Raw script, event functions, generation DSLs |
| `06-compiler-backend.md` | Discovery, invocation, diagnostics, results |
| `07-toolchain.md` | Bundling strategy, wheel layout, licensing |
| `08-cross-platform.md` | Platform matrix, Wine, signing off-Windows |
| `09-errors-testing.md` | Exceptions, diagnostics, testing strategy |
| `10-distribution.md` | Wheels, CLI, CI, versioning |
| `11-vidownloader.md` | Worked end-to-end example |
| `12-open-questions.md` | Unresolved decisions for discussion |
| `research/RESEARCH.md` | Evidence base: the Inno Setup 7 research digest |

## Status

Design phase. No implementation exists yet; nothing here is API-stable. Decisions
are recorded in `12-open-questions.md` until resolved, then folded into the
relevant doc.
