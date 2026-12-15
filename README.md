<div align="center">

# inno

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Beta-orange.svg)](CHANGELOG.md)

**A Python SDK for authoring Inno Setup installers**

Define a Windows installer with typed Python classes, generate a valid `.iss`
script, import an existing `.iss` back into Python objects, and compile through
Inno Setup's `ISCC.exe`.

</div>

## Status

This is a **beta** (`0.1.0-beta.1`). The API works and is tested, but it can
still change before `0.1.0` stable. It is not on PyPI yet, so install from
source for now.

Implemented today:

- Typed models for the main Inno Setup sections: Setup, Languages, Messages,
  Types, Components, Tasks, Dirs, Files, Icons, INI entries, Registry, Run and
  UninstallRun, InstallDelete and UninstallDelete.
- `.iss` generation with validation before anything is written.
- Approximate `.iss` import back into Python objects. Import is a migration
  aid, not a lossless round trip for every hand-written script.
- Pascal Script `[Code]` helpers, including event functions.
- Inno Setup preprocessor defines, includes, and raw directives.
- A compiler backend around `ISCC.exe` with structured diagnostics.
- A CLI for building, validating, inspecting, and version reporting.
- A tested builder for optional toolchain wheels carrying the unmodified
  official Inno Setup binaries. See [Toolchain](#toolchain) for what is and
  is not shipped yet.

Not implemented yet:

- PyPI publishing. The driver and toolchain wheels are built for GitHub
  releases first.
- A native ARM64 Inno Setup compiler. Upstream does not ship one.
- MSI output. Inno Setup builds EXE installers, and so does this SDK.

## Install from source

```sh
git clone https://github.com/farhaanaliii/inno
cd inno
uv sync
uv run pytest
```

Python 3.10 or newer. The driver itself has no runtime dependencies.

## Quick start

```python
from inno import App, File, Icon, Installer, Setup, SetupArchitecture, Task

installer = Installer(
    app=App(name="MyApp", version="1.0.0", publisher="Example Publisher"),
    setup=Setup(
        app_name="MyApp",
        app_version="1.0.0",
        app_publisher="Example Publisher",
        default_dir_name=r"{autopf}\MyApp",
        default_group_name="MyApp",
        output_base_filename="MyApp-1.0.0-setup",
        setup_architecture=SetupArchitecture.X64,
        architectures_allowed="x64compatible",
        architectures_install_in_64bit_mode="x64compatible",
    ),
)

installer.files.add(File(source=r"build\MyApp.exe", dest_dir="{app}"))
installer.icons.add(Icon(name=r"{group}\MyApp", filename=r"{app}\MyApp.exe"))
installer.tasks.add(
    Task(
        name="desktopicon",
        description="Create a desktop shortcut",
        group_description="Additional shortcuts:",
    )
)
installer.icons.add(
    Icon(name=r"{autodesktop}\MyApp", filename=r"{app}\MyApp.exe", tasks="desktopicon")
)

installer.generate("installer.iss")
```

A runnable version lives in
[examples/basic_installer.py](examples/basic_installer.py):

```sh
uv run python examples/basic_installer.py
```

Script generation works on any operating system. Compiling the generated
script needs `ISCC.exe`, which is a Windows program.

## Compiling

Point the SDK at your own Inno Setup installation explicitly:

```python
from pathlib import Path

from inno import Compiler, Toolchain

toolchain = Toolchain(iscc_path=Path(r"C:\Program Files\Inno Setup 7\ISCC.exe"))
compiler = Compiler(toolchain=toolchain)
result = compiler.compile(installer, output_dir="dist")
print(result.success, result.output_path)
for diagnostic in result.diagnostics:
    print(diagnostic.severity, diagnostic.message)
```

The same works from the CLI, with either a Python project file defining an
`installer` object or a raw `.iss` script:

```sh
uv run inno build installer.py -o dist --iscc-path "C:\Program Files\Inno Setup 7\ISCC.exe"
uv run inno build installer.iss -o dist
uv run inno validate installer.iss
uv run inno version
```

On Linux or macOS, generation and validation work natively. Compilation needs
Wine with an explicit `ISCC.exe` path, or a Windows machine or CI runner.

## Toolchain

Inno Setup 7 ships two compiler editions. Both are allowed to be bundled, and
this project builds a wheel for each:

| Wheel | Upstream edition | Runs on | Builds |
|---|---|---|---|
| `inno-toolchain-win-amd64` | Inno Setup 7.1.1 x64 (`innosetup-7.1.1-x64.exe`) | 64-bit Windows | x86 and x64 installers |
| `inno-toolchain-win32` | Inno Setup 7.1.1 x86 (`innosetup-7.1.1-x86.exe`) | 32-bit and 64-bit Windows | x86 and x64 installers |

Compiler bitness does not decide installer bitness. Either edition builds a
32-bit installer by default, and `SetupArchitecture=x64` (in this SDK,
`SetupArchitecture.X64`) builds a 64-bit installer. There is no native ARM64
compiler edition upstream; x64 and x86 compilers can still target Arm64
applications through the architecture directives, and Windows 11 on Arm can run
x64 binaries through emulation.

### Bundling and license

Bundling is permitted by the Inno Setup license. It grants anyone permission to
use, alter, and redistribute Inno Setup for any purpose, including commercial
applications, provided that binary redistributions retain the copyright notices
and website addresses currently in place, the origin is not misrepresented, and
modified versions are plainly marked. See
[the official license](https://jrsoftware.org/files/is/license.txt) and
[NOTICE.md](NOTICE.md).

The builder in
[scripts/build_toolchain_wheels.py](scripts/build_toolchain_wheels.py) follows
those conditions:

1. It downloads only the pinned official Inno Setup 7.1.1 installers from the
   `jrsoftware/issrc` GitHub release.
2. It verifies the SHA-256 of each installer and stops on a mismatch.
3. On Windows it silently installs each edition into a build directory.
4. It packages the installed tree unmodified, including `license.txt`,
   `ISCC.exe`, `ISCmplr.dll`, languages, and stubs.
5. It omits only the Compiler IDE, examples, and the Inno Setup uninstaller.
   No included binary is modified.

Build both wheels on Windows:

```powershell
uv run python scripts/build_toolchain_wheels.py --edition both --out dist-toolchain
```

Or package an already installed tree on any operating system:

```sh
uv run python scripts/build_toolchain_wheels.py \
  --edition win_amd64 --tree-dir "/path/to/Inno Setup 7" --out dist-toolchain
```

Honest limit: the builder and its wheel layout are tested, and CI compiles a
real installer with both editions on Windows. The toolchain wheels are not on
PyPI yet, and the driver does not depend on them automatically yet. Until that
release step is done, compiling still needs an explicit `ISCC.exe` path or a
locally built toolchain wheel installed by hand. `Toolchain.discover()` already
knows how to find an installed `inno-toolchain-win-amd64` or
`inno-toolchain-win32` wheel.

Using Inno Setup commercially? Its authors request that commercial users
purchase a license. That request is separate from the redistribution license
above: https://jrsoftware.org/inno-setup/purchase

## Importing an existing script

```python
from inno import import_iss

installer = import_iss("existing-installer.iss")
installer.validate()
print(len(installer.files), len(installer.tasks), len(installer.run))
installer.generate("regenerated.iss")
```

Import covers the common section shapes. Exotic hand-written constructs may
need raw sections or manual cleanup, and the importer says so instead of
silently guessing where it can.

## Project layout

- `src/inno/` - the SDK: section models, emitter, importer, compiler backend,
  toolchain discovery, and CLI.
- `tests/` - pytest suite, including toolchain wheel packaging tests.
- `examples/` - runnable examples.
- `scripts/build_toolchain_wheels.py` - pinned, checksum-verified toolchain
  wheel builder.
- `scripts/bump-version.sh` - updates every driver version spot in one run.
- `docs/` - design and reference docs. Where a doc describes planned work, it
  says so.

## Development

```sh
uv sync
uv run pytest
uv run ruff check src tests scripts examples
uv run ruff format --check src tests scripts examples
uv build
```

CI runs on Ubuntu and Windows for code changes only. A separate Windows job
downloads both pinned Inno Setup editions, builds both toolchain wheels,
installs the x64 wheel, and compiles a real installer with each edition, so
bundling is proven against the real compiler and not just unit tests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports go through
[SECURITY.md](SECURITY.md), not public issues.

## License

The SDK is MIT, see [LICENSE](LICENSE). Copyright (c) 2026 Farhan Ali.

Inno Setup itself is by Jordan Russell and Martijn Laan and is not part of the
SDK source. Toolchain wheels redistribute its unmodified binaries under the
Inno Setup license, with `license.txt` included. See [NOTICE.md](NOTICE.md).
This project is not affiliated with or endorsed by the Inno Setup authors.
