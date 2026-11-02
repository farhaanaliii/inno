# Cross-Platform Strategy

Four distinct concepts, kept separate: (1) the platform Python runs on,
(2) the platform/architecture of the compiler, (3) the platform/architecture
the installer targets, (4) compatibility-layer requirements. The SDK never
conflates them.

## Capability matrix

| Host | Author | Generate | Validate | Compile |
|---|---|---|---|---|
| Windows x64 | yes | yes | yes | yes, bundled toolchain |
| Windows x86 | yes | yes | yes | yes, bundled toolchain |
| Windows ARM64 | yes | yes | yes | via x64 emulation or PATH ISCC; no ARM64-native compiler exists |
| Linux x86_64 | yes | yes | yes | via Wine (documented recipe) or remote Windows |
| macOS (Intel/ARM) | yes | yes | yes | via Wine (x86_64 container/VM) or remote Windows |

Generated installers are Windows PEs and run on Windows only (x86, x64, ARM64
targets via `ArchitecturesAllowed` / `SetupArchitecture`).

## Windows

The happy path: `pip install inno-setup` pulls the matching toolchain wheel,
`Toolchain.discover()` finds `ISCC.exe` via `importlib.resources`, compilation
just works.

## Linux / macOS: Wine

Wine is a compatibility layer that runs Windows executables on Linux/macOS
without a Windows license or VM. There is no Linux/macOS-native ISCC — the
compiler is a Delphi Win32/Win64 PE — so Wine is what lets the Windows-only
`ISCC.exe` run on a Linux CI machine.
The supported off-Windows route is Wine, following the proven amake recipe:

- Headless via Xvfb (Wine wants X11 libs even for the console compiler; the
  Inno *installer* itself needs a display).
- The script and all source files must live under Wine-visible mounted paths.
- Capture the exit code from `wine` itself; `wineserver -k` cleanup afterwards.
- Expect emulation overhead on the compression phase.

For v1 this is a **documented recipe** (Dockerfile template in the repo), not a
first-class backend: the SDK exposes the hooks (custom `iscc_path`, working
dir, env) that make `wine iscc` work, and validates the recipe in CI. Whether a
built-in `wine` backend lands in v0.1 is an open question.

## Signing off-Windows

ISCC's `SignTool=` execution of `signtool.exe` does not work under Wine. The
strategy: compile **unsigned** under Wine, then sign the produced `setup.exe`
natively with **osslsigncode** (Authenticode-equivalent output, including
hardware-token flows). The SDK documents this two-step; a `sign()` helper that
shells out to osslsigncode is a candidate for v0.2.

## Remote Windows builds

For teams with a Windows build host: the SDK's clean subprocess interface and
the `inno build` CLI compose naturally with SSH/CI runners. No special
"remote" mode in v1 — plain composability.

## Hard boundaries

- `compiler.compile()` on Linux/macOS without Wine/a toolchain raises
  `ToolchainNotFoundError` explaining exactly what's missing and what the
  options are. No silent degradation, no fake success.
- `[Code]` cannot be validated without ISCC (Windows or Wine). Generation and
  structural validation work everywhere; Pascal correctness needs the compiler.
