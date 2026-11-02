from datetime import timedelta
from pathlib import Path

import pytest

from inno.compiler import (
    BuildResult,
    Compiler,
    Diagnostic,
    parse_jsonl_diagnostics,
    parse_text_diagnostics,
)
from inno.enums import Severity
from inno.errors import CompileError, PreprocessError, ToolchainNotFoundError
from inno.toolchain import Toolchain

SAMPLE_ERROR = """\
Error on line 56 in data\\inno\\base.iss: Column 40:
Type mismatch.
Compile aborted.
"""

SAMPLE_WARNING = """\
Warning: Some warning text here.
"""

SAMPLE_JSONL = """\
{"line": 56, "filename": "base.iss", "message": "Type mismatch.", "severity": "error"}
{"message": "Some warning.", "severity": "warning"}
{"message": "Compiling..."}
not json at all
"""


def test_parse_text_error_with_column():
    diags = parse_text_diagnostics(SAMPLE_ERROR)
    assert len(diags) == 1
    d = diags[0]
    assert d.severity is Severity.ERROR
    assert d.line == 56
    assert d.column == 40
    assert d.file == Path("data\\inno\\base.iss")
    assert d.message == "Type mismatch."
    assert "Error on line 56" in d.raw


def test_parse_text_warning_without_location():
    diags = parse_text_diagnostics(SAMPLE_WARNING)
    assert len(diags) == 1
    assert diags[0].severity is Severity.WARNING
    assert diags[0].line is None
    assert diags[0].message == "Some warning text here."


def test_parse_text_ignores_noise():
    diags = parse_text_diagnostics("Compiling...\nDone.\n")
    assert diags == []


def test_parse_jsonl():
    diags = parse_jsonl_diagnostics(SAMPLE_JSONL)
    assert len(diags) == 3
    assert diags[0].severity is Severity.ERROR
    assert diags[0].line == 56
    assert diags[0].file == Path("base.iss")
    assert diags[0].column is None
    assert diags[1].severity is Severity.WARNING
    assert diags[2].severity is Severity.INFO


class FakeCompiler(Compiler):
    def __init__(self, returncode=0, stdout="", stderr=""):
        super().__init__(
            toolchain=Toolchain(iscc_path=Path("iscc"), version="7.1.1", edition="test")
        )
        self._fake = (returncode, stdout, stderr)
        self.seen_argv = None

    def _run(self, argv, timeout, cwd, env):
        self.seen_argv = argv
        returncode, stdout, stderr = self._fake
        return returncode, stdout, stderr, timedelta(seconds=1)


def test_argv_building():
    c = FakeCompiler()
    c.compile(
        "x.iss",
        output_dir="dist",
        defines={"A": "b"},
        sign_tool=("s", "signtool $p"),
        no_compression=True,
    )
    argv = c.seen_argv
    assert argv[0] == "--messages-jsonl"
    assert "--output-dir=dist" in argv
    assert "/dA=b" in argv
    assert "/Ss=signtool $p" in argv
    assert "--no-compression" in argv
    assert argv[-1] == "x.iss"


def test_argv_no_jsonl_on_old_toolchain():
    c = FakeCompiler()
    c.toolchain = Toolchain(iscc_path=Path("iscc"), version="6.2.0", edition="test")
    c.compile("x.iss")
    assert "--messages-jsonl" not in c.seen_argv


def test_failed_compile_result():
    c = FakeCompiler(returncode=2, stderr=SAMPLE_ERROR)
    c.toolchain = Toolchain(iscc_path=Path("iscc"), version="6.2.0", edition="test")
    result = c.compile("x.iss")
    assert not result.success
    assert result.returncode == 2
    assert len(result.errors) == 1
    assert result.output_path is None


def test_compile_or_raise():
    c = FakeCompiler(returncode=2, stderr=SAMPLE_ERROR)
    with pytest.raises(CompileError) as exc_info:
        c.compile_or_raise("x.iss")
    assert isinstance(exc_info.value.result, BuildResult)


def test_success_parses_output_filename(tmp_path):
    exe = tmp_path / "Setup.exe"
    exe.write_bytes(b"fake")
    stdout = f"Successful compile (1.234 sec). Resulting Setup program filename is:\n{exe}\n"
    c = FakeCompiler(returncode=0, stdout=stdout)
    result = c.compile("x.iss", output_dir=str(tmp_path))
    assert result.success
    assert result.output_path == exe


def test_preprocess_failure_raises():
    c = FakeCompiler(returncode=2, stdout=SAMPLE_ERROR)
    with pytest.raises(PreprocessError):
        c.preprocess("x.iss")


def test_toolchain_version_tuple():
    assert Toolchain(iscc_path=Path("x"), version="7.1.1", edition="t").version_tuple == (7, 1, 1)
    assert Toolchain(iscc_path=Path("x"), version="unknown", edition="t").version_tuple == ()
    assert Toolchain(iscc_path=Path("x"), version="7.1.1", edition="t").supports_jsonl
    assert not Toolchain(iscc_path=Path("x"), version="6.0", edition="t").supports_jsonl


def test_discover_fails_cleanly_without_bundled_toolchain():
    with pytest.raises(ToolchainNotFoundError) as exc_info:
        Toolchain.discover()
    assert "pip install inno-toolchain-win-amd64" in str(exc_info.value)


def test_discover_does_not_sniff_the_system(monkeypatch, tmp_path):
    fake_iscc = tmp_path / "ISCC.exe"
    fake_iscc.write_bytes(b"fake")
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("INNO_SETUP_DIR", str(tmp_path))
    with pytest.raises(ToolchainNotFoundError):
        Toolchain.discover()


def test_explicit_toolchain_accepts_a_path():
    toolchain = Toolchain(iscc_path=Path("/nonexistent/ISCC.exe"), version="7.1.1")
    assert toolchain.edition == "explicit"
    assert toolchain.supports_jsonl


def test_explicit_toolchain_probes_version_gracefully():
    toolchain = Toolchain(iscc_path=Path("/nonexistent/ISCC.exe"))
    assert toolchain.version == "unknown"
    assert not toolchain.supports_jsonl


def test_diagnostic_is_frozen():
    d = Diagnostic(Severity.ERROR, "m", None, None, None, "raw")
    with pytest.raises(AttributeError):
        d.message = "x"
