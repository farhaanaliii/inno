# Compiler Backend

Subprocess execution of `ISCC.exe`. Deliberately not overengineered: one
`Compiler` class, one result type, one diagnostic type.

## Discovery

```python
from inno import Toolchain

toolchain = Toolchain.discover()
# 1. bundled toolchain wheel (importlib.resources) — preferred
# 2. INNO_SETUP_DIR environment variable
# 3. PATH lookup (iscc)
# 4. well-known install locations (Windows)
print(toolchain.iscc_path, toolchain.version)  # 7.1.1
```

`Toolchain.discover()` raises `ToolchainNotFoundError` with a clear message
when nothing is found — including on Linux/macOS without Wine, where it says
exactly that instead of failing cryptically. Discovery never downloads anything.

## Compilation

```python
from inno import Compiler

compiler = Compiler(toolchain)
result = compiler.compile(
    script="installer.iss",      # or an Installer document directly
    output_dir="dist/",
    defines={"BuildType": "release"},  # /dBuildType=release
    sign_tool=("MySign", "signtool.exe sign /f cert.pfx $p"),  # /S
    no_compression=False,
    timeout=600,
)
```

- Accepts a path or an `Installer` (which is serialized to a temp `.iss` first).
- `output_dir` maps to ISCC's `/O`; public defines to `/d`; named sign tools to
  `/S`. No compression/signing toggles map to the documented flags.
- Timeouts kill the process group; cancellation is cooperative via the same path.
- Working directory and environment are explicit parameters, not ambient state.
- Temp files live under a managed temp dir and are cleaned up unless the build
  fails and `keep_temp=True` was passed (for debugging).

## BuildResult and Diagnostic

```python
result.success        # bool — exit code 0
result.output_path    # Path to the produced setup.exe (from OutputDir/BaseFilename)
result.duration       # timedelta
result.diagnostics    # list[Diagnostic]
result.stdout         # captured text, kept for forensics

diag.severity         # ERROR | WARNING | INFO
diag.file, diag.line, diag.column, diag.message
```

Exit codes: 0 success, 1 bad command line / fatal internal error, 2 compile
failed. Diagnostics come from two sources, preferred in order:

1. `--messages-jsonl` (ISCC 7.1+) — structured JSONL, parsed directly. Its
   schema is undocumented; the implementation reads `issrc`'s `ISCC.dpr` /
   `Compile.pas` as ground truth and pins behavior with tests.
2. Text fallback — the stable `Error on line <N> in <file>: Column <M>:
   <message>` format plus `Compile aborted.`, parsed with a tested regex.

Warnings are never swallowed: they are `Diagnostic`s even when the build
succeeds.

## Async

```python
result = await compiler.compile_async(script="installer.iss", output_dir="dist/")
```

`compile_async` runs the same subprocess path on a worker thread
(`asyncio.to_thread`). No separate implementation to drift out of sync, no
callback machinery.

## Validation without compiling

```python
compiler.preprocess("installer.iss")  # iscc --preprocess -e: ISPP errors only
```

The cheapest reliable validator: preprocessor output for the ISPP layer, a full
compile for everything else. Offline structural checks live in
`installer.validate()` (see `02-section-models.md`).

## Existing scripts

Any `.iss` — including ones using features the object model doesn't understand —
compiles through the same backend untouched. The compiler never requires the
document model.
