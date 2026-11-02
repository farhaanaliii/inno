from pathlib import Path

import pytest

from inno.app import App
from inno.document import Installer
from inno.errors import IssValidationError
from inno.sections import File
from inno.setup import Setup


def make_installer() -> Installer:
    installer = Installer(app=App(name="X", version="1.0"))
    installer.setup = Setup(app_name="X", app_version="1.0")
    installer.files.add(File(source="a.exe", dest_dir="{app}"))
    return installer


def test_setup_assignable_after_construction():
    installer = Installer(app=App(name="X", version="1.0"))
    assert installer.setup is None
    installer.setup = Setup(app_name="X", app_version="1.0")
    installer.files.add(File(source="a.exe", dest_dir="{app}"))
    assert "[Setup]" in installer.to_iss()


def test_validate_requires_setup_and_files():
    installer = Installer(app=App(name="X", version="1.0"))
    with pytest.raises(IssValidationError):
        installer.validate()
    installer.setup = Setup(app_name="X", app_version="1.0")
    with pytest.raises(IssValidationError):
        installer.validate()


def test_generate_writes_file(tmp_path: Path):
    installer = make_installer()
    target = installer.generate(tmp_path / "sub" / "installer.iss")
    assert target.exists()
    text = target.read_text(encoding="utf-8")
    assert "[Setup]" in text
    assert "AppName=X" in text


def test_generate_is_atomic(tmp_path: Path):
    installer = make_installer()
    target = tmp_path / "installer.iss"
    installer.generate(target)
    assert not (tmp_path / "installer.iss.tmp").exists()


class StubCompiler:
    def __init__(self):
        self.calls = []
        self.script_text = ""

    def compile(self, script, output_dir=None, defines=None, timeout=600):
        self.script_text = Path(script).read_text(encoding="utf-8")
        self.calls.append((script, output_dir, defines, timeout))
        return "fake-result"


def test_build_serializes_and_delegates(tmp_path: Path):
    installer = make_installer()
    stub = StubCompiler()
    result = installer.build(tmp_path / "dist", compiler=stub)
    assert result == "fake-result"
    script, _, _, _ = stub.calls[0]
    assert Path(script).suffix == ".iss"
    assert stub.script_text.startswith("[Setup]")
    assert not Path(script).exists()
