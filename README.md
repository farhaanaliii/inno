<div align="center">

# inno

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Design%20Phase-orange.svg)](docs/DESIGN.md)

**A comprehensive, cross-platform Python SDK for Inno Setup 7**

</div>

`inno` is a Python-native SDK for authoring, generating, and compiling Inno Setup
installers. Define complete installers with Python classes, generate valid `.iss`
scripts, and compile them through a bundled Inno Setup toolchain — without writing
Pascal-flavored configuration by hand and without hunting down compiler binaries.

## Status

This project is in the **design phase**. The architecture is being researched and
finalized before any implementation begins. No installable package exists yet.

The technical design lives in [docs/DESIGN.md](docs/DESIGN.md). It covers the
proposed public API, module structure, section models, serialization, the compiler
backend, toolchain bundling and cross-platform strategy, diagnostics, testing,
and distribution — plus the open design questions under discussion.

## Goals

- A clean, object-oriented Python API for every major Inno Setup section and directive.
- Predictable `.iss` generation with correct quoting, escaping, and section ordering.
- A dedicated compiler backend: discovery, invocation, structured diagnostics, build results.
- A bundled-toolchain experience: no manual Inno Setup download or configuration.
- Full-power escape hatches: raw Pascal Script and raw `.iss` passthrough always available.
- Cross-platform Python API: script authoring and validation everywhere; compilation wherever a toolchain can run.

## Non-goals

- Reimplementing the Inno Setup compiler or its Setup.e32 runtime stub.
- Pretending Python callbacks can run inside the compiled installer.
- Silent background downloads of toolchains.

## Layout

Source will live under `src/inno/`, tests under `tests/`, and design and reference
documentation under `docs/`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Farhan Ali.
