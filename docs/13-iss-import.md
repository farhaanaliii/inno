# `.iss` Import (v0.1)

The SDK reads existing `.iss` files into `Installer` documents — approximately,
in the first release. Generation is lossless; import is best-effort by design
and documented as such.

## API

```python
import inno

installer = inno.import_iss("legacy.iss")
installer.generate("regenerated.iss")
```

## What it handles

- **No ISPP evaluation.** There is no preprocessor in Python, so `#define`
  lines become `Define` entries — string literals as values, anything else as
  `ispp.expr(...)`. `#include` becomes an `Include` entry, unexpanded.
  Conditional blocks (`#if`/`#endif`) are kept as raw preprocessor entries,
  not evaluated.
- **Section split** on `[Section]` headers; entries split on `;` outside quoted
  strings.
- **Known entries map to models** (`File`, `Task`, `RegistryValue`, ...).
  Unknown entries are kept as raw section text — nothing is silently dropped.
- **`[Code]` is an opaque blob** — stored verbatim, never parsed.

## What it does not promise

- Lossless round-trip. ISPP evaluation, macro expansion, and Pascal parsing are
  out of scope; a script heavy on preprocessor metaprogramming imports as
  structure plus raw text.
- Semantic validation beyond what `validate()` does for hand-built documents.

## Testing

Corpus tests: the official Inno Setup examples plus the ViDownloader template
import and regenerate. The regenerated script must compile with ISCC, and the
produced installer must match the original's (checked via `innoextract`) —
structure preserved even where text differs.
