# Changelog

## Unreleased

- Toolchain wheel builder for the unmodified official Inno Setup 7.1.1 x64
  and x86 editions, checksum-pinned, with Windows CI compiling a real
  installer through both editions.
- Expanded README, runnable example, SECURITY.md, NOTICE.md, and GitHub
  issue and pull request templates.

## 0.1.0-beta.1

First public beta. Typed section models, `.iss` generation and approximate
import, Pascal Script helpers, preprocessor defines, CLI, and a compiler
backend that takes an explicit `ISCC.exe` path. The Inno Setup toolchain is
not bundled yet and the package is not on PyPI yet.
