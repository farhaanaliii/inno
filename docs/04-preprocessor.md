# Preprocessor and Definitions

ISPP runs inside ISCC at compile time. The SDK models the definitions it feeds
the preprocessor; it does not reimplement ISPP.

## Defines

```python
installer.defines.add(Define("MyAppName", "ViDownloader"))
installer.defines.add(Define("MyAppVersion", "2.28.0", public=True))
```

- `Define(name, value, public=False)`: emitted as `#define Name "value"` at the
  top of the script. `public=True` marks it overridable from the ISCC command
  line (`/dName=value`); the compiler backend passes public defines through.
- Values are quoted and escaped for ISPP string syntax. Non-string values
  (`int`, bool) map to ISPP literals.
- **Expression defines.** Some defines are ISPP expressions, not literals
  (`#define MyAppAssocName MyAppName + " File"`). For those, the value is
  `ispp.expr(...)` and the emitter writes it raw, unquoted:
  `Define("MyAppAssocName", ispp.expr('MyAppName + " File"'))`.
- `#undef`, `#dim`, and `#include` are modeled as `Undef`, `Dim`, and `Include`
  entries in the same collection, emitted in order.

## Generated defines

`App` metadata auto-generates the conventional block, so hand-written scripts
like the ViDownloader reference keep working unchanged:

```iss
#define MyAppName "ViDownloader"
#define MyAppVersion "2.28.0"
#define MyAppPublisher "FTools"
```

Generation is explicit and visible: `installer.defines.from_app()` populates
them, and the user can inspect, override, or delete each one. Nothing is
injected silently at emit time.

## Inline interpolation

ISPP's `{#Name}` inline form is available through a small helper for hand-built
strings:

```python
from inno import ispp
setup = Setup(default_dir_name=ispp.inline("MyAppName", prefix=r"{autopf}\FTools\\"))
# -> {autopf}\FTools\{#MyAppName}
```

The helper only builds the `{#...}` syntax; evaluation stays in the compiler.

## Conditionals and expressions

`#if` / `#elif` / `#else` / `#endif` blocks are modeled as `IfDef`/`If` nodes
holding child entries, for the common cases (edition gating, debug flags).
Arbitrary ISPP programs remain the preprocessor's business — complex logic goes
through raw passthrough lines, not a Python AST of ISPP.

## Escaping contract

The emitter guarantees: a `Define` value containing quotes, backslashes, or
newlines produces a valid ISPP string literal. This is tested against real ISCC
behavior (see `09-errors-testing.md`), not assumed from the docs.
