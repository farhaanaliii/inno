# Toolchain Bundling

Status: wheel builder implemented and tested, wheels not published yet. No
Inno Setup binaries are in this repo. Today compiling needs an explicit
`ISCC.exe` path or a locally built toolchain wheel installed by hand.
`scripts/build_toolchain_wheels.py` downloads the pinned official Inno Setup
7.1.1 x64 and x86 installers, verifies SHA-256, silently installs each edition
on Windows, and packages the unmodified tree including `license.txt`. CI
builds both wheels and compiles a real installer with both editions.

## Distribution shape

Three PyPI distributions:

- **`inno-setup`** — the pure-Python driver (`py3-none-any`). Depends on the
  toolchain wheels conditionally:
  `inno-toolchain-win-amd64; sys_platform == "win32" and platform_machine == "AMD64"`,
  `inno-toolchain-win32; sys_platform == "win32" and platform_machine == "x86"`.
  On Linux/macOS it installs cleanly with no toolchain — generation and
  validation work; compilation raises a clear error.
- **`inno-toolchain-win-amd64`** (`py3-none-win_amd64`) — the 64-bit Inno Setup
  7 edition tree.
- **`inno-toolchain-win32`** (`py3-none-win32`) — the 32-bit edition tree.

Both editions ship (decided) — the 32-bit edition still matters for x86 hosts
and `SetupArchitecture` edge cases.

Compiler bitness does not determine output installer bitness: either edition
builds 32-bit or 64-bit installers (`SetupArchitecture=x64` selects the 64-bit
stub). The default install pulls the edition matching the host.

## Wheel contents

The full official tree, unmodified: `ISCC.exe`, `ISCmplr.dll`, `ISPP.dll`,
`islzma32/64.exe`, `islzma.dll`, `isbzip.dll`, `isbunzip.dll`, `iszlib.dll`,
`Setup.e32`, `SetupLdr.e32` (+ 64-bit stub variants in the 64-bit edition),
`Default.isl`, `Languages/*.isl`, `ISSigTool.exe`, `ISPPBuiltins.iss`,
`Examples/`, and **`license.txt`**.

The builder writes each wheel directly with the correct platform tag and
`RECORD` hashes. Files live at the package root so
`importlib.resources.files(package) / "ISCC.exe"` resolves them. The Compiler
IDE, examples, and the Inno Setup uninstaller are omitted; included binaries
are unmodified.

## Licensing compliance

Inno Setup's license is a short BSD-style permissive license that explicitly
permits redistribution of unmodified binaries for any purpose, including
commercial use, with no copyleft. The `Tools.InnoSetup` NuGet package is the
established precedent for third-party repackaging. The SDK honors the
conditions:

1. Binaries ship **unmodified** (any modified file would be plainly relabeled).
2. Copyright notices stay intact (they live in the binaries' version resources
   and About dialogs).
3. `license.txt` is included in every toolchain wheel.
4. The SDK docs acknowledge Jordan Russell / Martijn Laan as the toolchain
   authors; the SDK never claims authorship of Inno Setup itself.

Before the first toolchain release, `license.txt` is re-verified against a real
Inno Setup 7 install (the issrc tree still carries 6.x-era copyright dates).

## Discovery

`Toolchain.discover()` looks in exactly one place: the bundled toolchain
wheels (`inno-toolchain-win-amd64`, `inno-toolchain-win32`), found through
`importlib.resources`. It never sniffs `PATH`, the registry, or well-known
install directories — the SDK brings its own toolchain, no matter what.

The only way to use a different `ISCC.exe` (for example under Wine on Linux)
is to say so explicitly: `Toolchain(iscc_path=...)` in Python, or
`--iscc-path` on the CLI. An explicit path also probes `iscc --version` once,
so `--messages-jsonl` support is still detected correctly.

## Versioning

Toolchain wheels track upstream Inno Setup releases independently of the driver:
`inno-toolchain-win-amd64` version `7.1.1` means Inno Setup 7.1.1, byte
comparable to the official installer. The driver **pins an exact toolchain
version per release** (decided) — reproducible builds over flexible ranging.
`toolchain.version` reports the pinned build; `Toolchain.discover()` refuses a
mismatched toolchain with `ToolchainVersionError` instead of compiling
subtly wrong.

## What is not bundled

- The IDE (`ISIDE.exe`, formerly `Compil32.exe`) - optional; omitted unless a use case demands it.
- Wine, signtool, certificates. Platform concerns stay on the platform side
  (see `08-cross-platform.md`).
