from inno import errors
from inno.enums import Compression, Privileges, RegistryRoot, RegistryValueType, Severity


def test_hierarchy():
    assert issubclass(errors.IssValidationError, errors.InnoError)
    assert issubclass(errors.ToolchainNotFoundError, errors.InnoError)
    assert issubclass(errors.ToolchainVersionError, errors.InnoError)
    assert issubclass(errors.PreprocessError, errors.InnoError)
    assert issubclass(errors.CompileError, errors.InnoError)
    assert issubclass(errors.SignError, errors.InnoError)


def test_preprocess_error_carries_diagnostics():
    err = errors.PreprocessError("bad define")
    assert err.diagnostics == ()


def test_enum_spellings():
    assert Compression.LZMA2_MAX.value == "lzma2/max"
    assert Compression.NONE.value == "none"
    assert Privileges.ADMIN.value == "admin"
    assert Privileges.LOWEST.value == "lowest"
    assert RegistryRoot.HKLM64.value == "HKLM64"
    assert RegistryValueType.QWORD.value == "qword"
    assert Severity.ERROR.value == "error"


def test_compression_covers_documented_levels():
    values = {c.value for c in Compression}
    assert "zip/9" in values
    assert "bzip/1" in values
    assert "lzma/ultra" in values
    assert "lzma2/ultra64" in values


def test_plain_enum_members_are_not_strings():
    assert not isinstance(Compression.LZMA2_MAX, str)
    assert Compression("lzma2/max") is Compression.LZMA2_MAX
