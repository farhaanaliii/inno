import pytest

from inno import defines
from inno.defines import Define, Defines, Include, Undef
from inno.errors import IssValidationError


def test_define_string_value_is_quoted():
    assert (
        Define(name="MyAppName", value="ViDownloader").emit() == '#define MyAppName "ViDownloader"'
    )


def test_define_expression_is_raw():
    d = Define(name="MyAppAssocName", value=defines.expr('MyAppName + " File"'))
    assert d.emit() == '#define MyAppAssocName MyAppName + " File"'


def test_define_int_and_bool():
    assert Define(name="N", value=3).emit() == "#define N 3"
    assert Define(name="B", value=True).emit() == "#define B 1"


def test_define_quotes_are_doubled():
    assert Define(name="Q", value='a"b').emit() == '#define Q "a""b"'


def test_define_rejects_bad_name():
    with pytest.raises(IssValidationError):
        Define(name="has space", value="x")


def test_inline_helper():
    assert defines.inline("MyAppName") == "{#MyAppName}"
    assert defines.inline("MyAppName", prefix="{autopf}\\") == r"{autopf}\{#MyAppName}"


def test_inline_rejects_empty():
    with pytest.raises(IssValidationError):
        defines.inline("  ")


def test_undef_and_include():
    assert Undef(name="X").emit() == "#undef X"
    assert Include(path="common.iss").emit() == '#include "common.iss"'


def test_from_app_generates_conventional_block():
    d = Defines()
    d.from_app(
        name="ViDownloader",
        version="2.28.0",
        publisher="FTools",
        url="https://ftoolz.org",
        exe_name="ViDownloader.exe",
    )
    assert d.emit() == (
        '#define MyAppName "ViDownloader"\n'
        '#define MyAppVersion "2.28.0"\n'
        '#define MyAppPublisher "FTools"\n'
        '#define MyAppURL "https://ftoolz.org"\n'
        '#define MyAppExeName "ViDownloader.exe"'
    )
    assert len(d) == 5
