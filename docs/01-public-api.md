# Public API

## Naming (proposal)

- **PyPI distribution:** `inno-setup` (proposed; availability to be checked —
  see `12-open-questions.md`).
- **Import name:** `inno`. Short, matches `from inno import Installer`, and
  avoids the stutter of `inno_setup`.
- **Toolchain wheels:** `inno-toolchain-win32` and `inno-toolchain-win-amd64`
  (`py3-none-win32` / `py3-none-win_amd64` tags), following the imageio-ffmpeg
  pattern of pure-Python tag plus platform tag for binary payloads.

## Top-level API

```python
from inno import Installer, App, Setup, File, Task

installer = Installer(
    app=App(
        name="ViDownloader",
        version="2.28.0",
        publisher="FTools",
        app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
        website="https://ftoolz.org",
    ),
    setup=Setup(
        default_dir_name=r"{autopf}\FTools\ViDownloader",
        wizard_style="modern",
        compression="lzma2/max",
        solid_compression=True,
    ),
)

installer.files.add(File(source="build/main.dist/ViDownloader.exe", dest_dir="{app}"))
installer.tasks.add(Task(
    name="desktopicon",
    description="{cm:CreateDesktopIcon}",
    group_description="{cm:AdditionalIcons}",
    flags=["unchecked"],
))

installer.generate("installer.iss")   # write the .iss file
result = installer.build("dist/")     # compile; returns BuildResult
print(result.success, result.duration)
for diag in result.diagnostics:
    print(diag.severity, diag.file, diag.line, diag.message)
```

Design notes on the sketch above:

- `Installer` is the document root. `app` and `setup` are constructor arguments
  because every installer needs them; everything else is a typed collection
  (`files`, `tasks`, `components`, `icons`, `registry`, `run`, `dirs`, `ini`,
  `languages`, `types`, `deletes`, `code`, `messages`).
- `build()` takes an output directory, not a file name: Inno decides the final
  file name from `OutputBaseFilename`. Returning a `BuildResult` with the
  produced path keeps that honest.
- No fluent-builder chains. Plain constructors, dataclasses, and `add()`.

## Module structure (proposed)

```
src/inno/
    __init__.py        # public re-exports only: Installer, App, Setup, ...
    py.typed
    document.py        # Installer, the document root
    app.py             # App metadata
    setup.py           # Setup settings ([Setup] directives)
    sections.py        # entry models: File, Dir, Icon, Task, Component, ...
    collections.py     # typed section collections with add/remove/find
    enums.py           # constrained values: Compression, Privileges, ...
    defines.py         # preprocessor defines and includes
    code.py            # Pascal Script units, event functions, raw blocks
    emit.py            # .iss serializer (document -> text)
    compiler.py        # Compiler backend, BuildResult, Diagnostic
    toolchain.py       # bundled toolchain discovery and version detection
    errors.py          # exception hierarchy
    validate.py        # offline validation without a compiler
    cli.py             # `inno build|validate|inspect|version`
```

One concern per module; no giant `models.py`. `__init__.py` re-exports the
public surface so `from inno import Installer` works, but every name also lives
at its canonical module path for precise imports.

## API principles

- **Explicit over fluent.** Constructors with keyword arguments; no
  `builder.with_x().with_y()` chains.
- **Dataclasses for entries, enums for constrained values.** `Setup.compression`
  is a `Compression` enum (`LZMA2_MAX`), not a free string; flag lists are
  validated sets of literals (see `02-section-models.md`).
- **Fail fast.** `__post_init__` validation raises `IssValidationError` on
  construction for contract violations (empty required fields, bad GUIDs,
  unknown flags). No silent coercion, no defaults injected onto existing data.
- **`pathlib` everywhere.** `source`, `generate()`, `build()` accept
  `str | PathLike`; everything is normalized to `Path` internally.
- **No dependencies.** The driver package is stdlib-only (`dataclasses`,
  `enum`, `pathlib`, `subprocess`, `asyncio`, `importlib.resources`). A
  dependency needs a concrete reason and a discussion first.
- **Build-time / install-time separation is structural.** Nothing in the API
  suggests a Python callable can run inside the installer. Pascal generation
  helpers produce *text*; the compiler bakes it in.
