# Serialization — Document to `.iss`

The emitter (`inno/emit.py`) turns an `Installer` document into `.iss` text.
Generated scripts are first-class outputs: valid, readable, deterministic.

## Section order

Fixed, matching the Inno Setup documentation order:

```
#define ...            (preprocessor, from defines.py)
[Setup]
[Languages]
[Messages]
[CustomMessages]
[Types]
[Components]
[Tasks]
[Dirs]
[Files]
[Icons]
[INI]
[Registry]
[InstallDelete]
[UninstallDelete]
[Run]
[UninstallRun]
[Code]
```

Empty sections are omitted. Raw passthrough blocks (see below) keep their
position relative to this order.

## Entry format

`[Setup]` uses `Directive=Value`; every other section uses
`Name: Value; Param: Value; Flags: a b c`. The emitter:

- Quotes a value when it contains spaces, semicolons, or is empty-but-meaningful,
  following Inno's quoting rules; doubles embedded `"` characters.
- Serializes enums to their exact Inno spelling (`lzma2/max`, `admin`).
- Joins flag sets in sorted order for determinism.
- Emits `True`/`False` booleans as Inno's `yes`/`no`.
- Never emits `None` fields.

## Determinism

Same document → byte-identical `.iss`, every time: sorted flags, fixed section
order, stable float formatting, `\r\n` line endings (Windows-native; Inno
accepts both, CRLF matches what its own tooling writes). This makes builds
reproducible and diffs meaningful.

## Comments

Entries carry an optional `comment` field, emitted as a `;` line above the
entry. Document-level `header_comment` goes at the top of the file. Comments are
data, not decoration — they round-trip through the model.

## `[Code]` handling

Pascal Script is emitted verbatim, exactly as supplied, after the `[Code]`
header. The emitter never reflows, reindents, or "fixes" it. Multiline blocks
are preserved byte-for-byte.

## Raw passthrough

For features the object model doesn't cover yet:

```python
installer.raw_sections.add("[ThirdParty]\nFoo: bar;")
installer.raw_setup_lines.add("SomeNewDirective=yes")
```

Raw text is emitted in place (setup lines inside `[Setup]`, sections in the
fixed order) and marked clearly in the output with a comment. This guarantees
the SDK never blocks an advanced user — and gives the model room to grow
without breaking anyone.

## API

```python
text = installer.to_iss()        # str
installer.generate("installer.iss")  # write to path (creates parents)
```

`generate()` writes atomically (temp file + rename) and returns the path.
