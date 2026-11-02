# Errors and Testing

## Exception hierarchy

```python
InnoError                    # base; never raised directly
├── IssValidationError       # model contract violated (construction or validate())
├── ToolchainNotFoundError   # no ISCC available; message names the platform gap
├── ToolchainVersionError    # toolchain present but too old for a feature
├── PreprocessError          # iscc --preprocess failed; carries diagnostics
├── CompileError             # compile failed; carries BuildResult + diagnostics
└── SignError                # signing step failed (v0.2+)
```

Errors carry structured data, not just strings: `CompileError.result` is the
full `BuildResult`, so callers can inspect diagnostics programmatically.
Messages are written for humans: what happened, what was expected, and what to
do next. No error is ever swallowed into an empty value.

## Diagnostic model

```python
@dataclass
class Diagnostic:
    severity: Severity        # ERROR, WARNING, INFO
    message: str
    file: Path | None
    line: int | None
    column: int | None
    raw: str                  # the original compiler line, always kept
```

`raw` is kept because parsers are lossy and forensics matter.

## Testing strategy

1. **Unit tests** — model construction, validation failures, collection
   invariants. Fast, no compiler.
2. **Golden serialization tests** — documents → expected `.iss` text, checked
   byte-for-byte. Determinism makes these stable.
3. **Property tests** — round-trip invariants (e.g. flag sets survive
   serialize; every enum member has an Inno spelling).
4. **Real-compiler tests (Windows CI)** — every golden `.iss` is compiled with
   the actual bundled ISCC on `windows-latest`. This is the ground truth for
   quoting, escaping, and directive validity. A golden test that ISCC rejects
   is a bug in the emitter, full stop.
5. **Wine compile test (Linux CI)** — the documented Wine recipe compiles a
   reference installer headlessly, proving the off-Windows path.
6. **Output inspection** — `innoextract` verifies the produced installers
   contain the expected files/registry entries.
7. **Diagnostic parser tests** — recorded ISCC outputs (errors, warnings,
   `--messages-jsonl` samples) parsed into expected `Diagnostic`s.
8. **Docs tests** — every code example in `docs/` is extracted and executed in
   CI, so the design docs never rot.

Test pyramid, not test theater: the Windows CI compile gate is what earns
trust. Anything the real compiler disagrees with is wrong, regardless of what
the docs or the help files claim.
