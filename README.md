<div align="center">

# inno

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Beta-orange.svg)](CHANGELOG.md)

**A Python SDK for authoring Inno Setup installers**

</div>

`inno` lets you define a Windows installer with Python classes, generate a
valid `.iss` script, import an existing `.iss` back into Python objects, and
compile through Inno Setup's `ISCC.exe` when you point it at one.

This is a **beta**. The API works and is tested, but it can still change
before `0.1.0` stable.

## Honest status

- Implemented: typed section models, `.iss` generation, approximate `.iss`
  import, Pascal Script helpers, preprocessor defines, CLI, and a compiler
  backend with structured diagnostics.
- **The Inno Setup toolchain is not bundled yet.** There are no
  `inno-toolchain-*` wheels and no binaries in this repo. Script authoring
  and generation work anywhere. Compiling needs your own `ISCC.exe`, passed
  explicitly with `Toolchain(iscc_path=...)` or `--iscc-path` on the CLI
  (for example under Wine on Linux).
- Bundling is planned, not done: separate platform wheels carrying the
  unmodified official Inno Setup tree. Inno Setup's license permits
  redistribution of its binaries, including commercial use, if copyright
  notices stay intact, modified versions are plainly marked, and the origin
  is not misrepresented. The plan and conditions are in
  [docs/07-toolchain.md](docs/07-toolchain.md). Until those wheels exist,
  this package does not download anything silently.
- Not on PyPI yet. Install from source for now.

## Install from source

```sh
git clone https://github.com/farhaanaliii/inno
cd inno
uv sync
uv run pytest
```

## Example

```python
from inno import App, File, Installer, Setup

installer = Installer(app=App(name="MyApp", version="1.0.0", publisher="Me"))
installer.setup = Setup(
    app_name="MyApp",
    app_version="1.0.0",
    default_dir_name=r"{autopf}\MyApp",
)
installer.files.add(File(source="build/MyApp.exe", dest_dir="{app}"))

installer.generate("installer.iss")
```

To compile, pass your own toolchain explicitly. See
[docs/06-compiler-backend.md](docs/06-compiler-backend.md).

## Docs

Design and reference docs live in [docs/](docs/), starting with
[docs/DESIGN.md](docs/DESIGN.md). Where a doc describes planned work
(bundled toolchain wheels, PyPI distribution), it says so.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE). Copyright (c) 2026 Farhan Ali.

Inno Setup itself is by Jordan Russell and Martijn Laan and is not part of
this package. This project is not affiliated with or endorsed by them.
