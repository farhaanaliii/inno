import inno
from inno import cli


def test_public_surface():
    assert inno.__version__ == "0.1.0"
    for name in inno.__all__:
        assert hasattr(inno, name), name


def test_ispp_namespace():
    assert inno.ispp.inline("X") == "{#X}"


def test_cli_version(capsys):
    assert cli.main(["version"]) == 0
    out = capsys.readouterr().out
    assert "inno 0.1.0" in out


def test_cli_inspect(tmp_path, capsys):
    script = tmp_path / "x.iss"
    script.write_text(
        '[Setup]\nAppName=X\nAppVersion=1.0\n[Files]\nSource: "a.exe"; DestDir: "{app}"\n',
        encoding="utf-8",
    )
    assert cli.main(["inspect", str(script)]) == 0
    out = capsys.readouterr().out
    assert "App: X 1.0" in out
    assert "Files: 1" in out


def test_cli_validate_structure(tmp_path, capsys, monkeypatch):
    from inno.errors import ToolchainNotFoundError

    class NoCompiler:
        def __init__(self):
            raise ToolchainNotFoundError("nope")

    script = tmp_path / "x.iss"
    script.write_text(
        '[Setup]\nAppName=X\nAppVersion=1.0\n[Files]\nSource: "a.exe"; DestDir: "{app}"\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(cli, "Compiler", NoCompiler)
    assert cli.main(["validate", str(script)]) == 0
    out = capsys.readouterr().out
    assert "Structure OK" in out
    assert "skipped" in out


def test_cli_validate_missing_file():
    assert cli.main(["validate", "nope.iss"]) == 2


def test_cli_build_missing_file():
    assert cli.main(["build", "nope.iss"]) == 2


def test_cli_build_bad_define():
    assert cli.main(["build", "nope.iss", "-d", "NoEquals"]) == 2
