# Section Models

One entry class per `[Section]` entry type, one typed collection per section.
Shared behavior goes through small mixins, not a god-class and not hundreds of
micro-classes.

## Entry classes

```python
@dataclass
class File:            # [Files]
    source: Path
    dest_dir: str
    dest_name: str | None
    flags: FileFlags          # validated set, e.g. {"recursesubdirs", "createallsubdirs"}
    check: str | None         # Pascal boolean expression
    components: str | None
    tasks: str | None
    ...

@dataclass
class Setup:           # [Setup] — the single settings object
    default_dir_name: str
    compression: Compression = Compression.LZMA2_MAX
    solid_compression: bool = True
    privileges_required: Privileges = Privileges.ADMIN
    ...

@dataclass
class Task:            # [Tasks]
    name: str
    description: str
    group_description: str | None
    flags: TaskFlags

@dataclass
class RegistryValue:   # [Registry]
    root: RegistryRoot      # HKLM, HKLM64, HKCU, ...
    subkey: str
    value_type: RegistryValueType  # NONE, STRING, EXPANDSZ, DWORD, ...
    value_name: str | None
    value_data: str | None
    ...
```

Full roster: `Setup`, `Language`, `Message`/`CustomMessage`, `Type`, `Component`,
`Task`, `File`, `Dir`, `Icon`, `IniEntry`, `RegistryValue`, `RunEntry`,
`DeleteEntry`, `App` (feeds `[Setup]` identity directives and `#define`s).

## Shared mixins

Most entries accept the same conditional knobs. Instead of repeating six
optional fields on twelve classes:

```python
@dataclass
class Conditioned:      # mixed into entries that support them
    check: str | None = None          # Pascal boolean expression
    components: str | None = None
    tasks: str | None = None
    languages: str | None = None
    min_version: str | None = None
    only_below_version: str | None = None

@dataclass
class Flaggable:        # mixed into entries with Flags:
    flags: frozenset[str]             # validated against the section's flag set
```

Each section declares its legal flag set once (from the directive reference in
`research/RESEARCH.md`); unknown flags raise at construction.

## Collections

```python
installer.files.add(File(...))
installer.files.remove("*.pdb")        # by source pattern
installer.files.find(dest_dir="{app}") # filtered view
len(installer.files)
```

Collections are typed (`Files`, `Tasks`, `Registry`, ...) wrapping a list with
`add`/`remove`/`find`/`clear` and iteration. They enforce per-section invariants
(`[Setup]`-level checks live on `Installer.validate()`): e.g. `Task` names must
be unique, `File.dest_dir` is required, `RegistryValue.root` must be a known
root key.

## Enums (constrained values)

`Compression` (`NONE`, `ZIP`, `BZIP`, `LZMA`, `LZMA2`, plus level variants like
`LZMA2_MAX`), `Privileges` (`ADMIN`, `LOWEST`), `WizardStyle`
(`CLASSIC`, `MODERN`), `RegistryRoot` (`HKCR`, `HKCU`, `HKLM`, `HKU`, `HKCC`,
plus 64-bit forms), `RegistryValueType`, `DeleteType` (`FILES`,
`FILESANDORDIRS`, `DIRIFEMPTY`), `Architectures` flags, `SignMode`. Enum members
serialize to their exact Inno spelling.

## Validation

- Construction-time: required fields present, enums valid, flags known, GUIDs
  well-formed (`App.app_id`), paths non-empty. Raises `IssValidationError`.
- Document-time: `installer.validate()` checks cross-section invariants without
  a compiler (duplicate names, dangling `Check` references are best-effort).
- Compile-time: ISCC is the ground truth; its diagnostics come back structured
  (see `06-compiler-backend.md`).

Validation never invents data: unknown input fails loudly instead of being
coerced into something plausible.
