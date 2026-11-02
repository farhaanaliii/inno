# Contributing to inno

## Design first

This project finalizes its architecture in `docs/DESIGN.md` before implementation.
Major design decisions are discussed and approved before code lands. If you want to
change the public API or module structure, start with the design document, not a
pull request.

## Development setup

This project uses `uv` for Python project and dependency management.

```sh
uv sync
uv run pytest
```

## Engineering rules

- Python 3.10 or newer. Use `pathlib` instead of `os.path`, built-in generics and
  `X | Y` union syntax instead of `typing.List` / `typing.Optional` / `typing.Union`.
- Write self-documenting code without comments; comment only logic that cannot
  explain itself. PascalCase for classes, snake_case for variables and functions.
- Strict contracts: no fallback coalescing on required fields, no dual-key fallback
  chains, never swallow errors by returning empty values, no injected defaults on
  existing entities. Fail fast and explicitly.
- Keep modules small and focused; prefer editing existing files over creating new
  ones unless a new file is strictly necessary.
- No new dependency without a concrete reason, discussed first.

## Tests

Every section model needs serialization round-trip coverage, and serialization must
be tested against real Inno Setup compiler behavior, not just golden strings.
