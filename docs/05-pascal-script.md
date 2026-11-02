# Pascal Script Support

`[Code]` is compiled to bytecode at compile time by RemObjects Pascal Script and
executed at install time. The SDK treats it accordingly: Python generates
*text*; ISCC compiles it; the installer runs it. There is no Python runtime
inside the installer, and the API never implies otherwise.

## The raw escape hatch (always available)

```python
installer.code.add_pascal("""
function InitializeSetup(): Boolean;
begin
    Result := True;
end;
""")
```

Raw blocks are stored verbatim and emitted verbatim under `[Code]`. This is the
primary interface for serious `[Code]` work, and it is never going away.

## Structured units

For generated code, `CodeUnit` groups related Pascal: uses clause, constants,
variables, functions, and event handlers.

```python
unit = CodeUnit(name="PrevVersion")
unit.add_function("""
function GetPreviousInstallDir(): String;
begin
    if RegKeyExists(HKLM, 'SOFTWARE\\FTools\\ViDownloader') then
        RegQueryStringValue(HKLM, 'SOFTWARE\\FTools\\ViDownloader', 'InstallDir', Result);
end;
""")
installer.code.add_unit(unit)
```

Units are concatenated in insertion order. Name collisions are the author's
responsibility — the SDK does not parse Pascal, so it cannot detect them.

## Event functions

A registry of the standard event signatures (`InitializeSetup`,
`CurStepChanged`, `InitializeWizard`, `InitializeUninstall`, ...) with their
Pascal signatures, for reference and for snippet generation. Registering a
second `InitializeSetup` raises: one definition per event per installer, merged
explicitly by the author if needed.

## Generation DSLs (decided: minimal)

Raw Pascal is the primary interface — decided against building a broad DSL set.
The SDK ships only the small generators the reference scripts prove necessary,
each producing Pascal *text*, documented as such, and fully replaceable by
`add_pascal()`:

- `previous_version_check(app_id, uninstall_key)` — `InitializeSetup` that
  detects a previous install via the registry and optionally runs its
  uninstaller first (the ViDownloader pattern; see `11-vidownloader.md`).
- `registry_helpers` — typed wrappers emitting `RegKeyExists`/`RegQuery*`
  snippets.
- `wizard_page(...)` — scaffolding for `CreateCustomPage` with controls.

Each generator is documented as text generation, covered by golden tests, and
fully replaceable by `add_pascal()`. No DSL grows into a shadow language: if a
pattern needs real logic, it belongs in raw Pascal.

## What the SDK will not do

- **Lint or compile `[Code]` without ISCC.** There is no embeddable RemObjects
  engine in Python and no public `.iss` grammar to build one on. Validation of
  Pascal means compiling with ISCC (Windows or Wine).
- **Python callbacks at install time.** Out of scope, permanently. The
  build-time/install-time boundary is drawn in the API shape, not just the docs.
- **Invent event semantics.** Behavior follows the official event reference;
  anything uncertain is verified against a real compile.
