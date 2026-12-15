from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "build_toolchain_wheels.py"
spec = importlib.util.spec_from_file_location("build_toolchain_wheels", SCRIPT)
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


def make_tree(root: Path) -> Path:
    tree = root / "tree"
    (tree / "Languages").mkdir(parents=True)
    (tree / "Examples").mkdir()
    for name in (
        "ISCC.exe",
        "ISCmplr.dll",
        "license.txt",
        "Compil32.exe",
        "ISIDE.exe",
        "unins000.exe",
    ):
        (tree / name).write_bytes(name.encode())
    (tree / "Languages" / "German.isl").write_bytes(b"isl")
    (tree / "Examples" / "Example1.iss").write_bytes(b"iss")
    return tree


@pytest.mark.parametrize("key", ["win_amd64", "win32"])
def test_build_wheel_contains_toolchain_and_license(tmp_path: Path, key: str) -> None:
    edition = module.EDITIONS[key]
    wheel = module.build_wheel(edition, make_tree(tmp_path), tmp_path / "dist")

    assert wheel.name.endswith(f"-py3-none-{edition.platform_tag}.whl")
    with zipfile.ZipFile(wheel) as zf:
        names = zf.namelist()
        assert f"{edition.package}/ISCC.exe" in names
        assert f"{edition.package}/ISCmplr.dll" in names
        assert f"{edition.package}/license.txt" in names
        assert f"{edition.package}/Languages/German.isl" in names
        assert not any("Compil32" in name for name in names)
        assert not any("ISIDE" in name for name in names)
        assert not any("unins" in name for name in names)
        assert not any("Examples" in name for name in names)
        metadata = zf.read(
            f"{edition.distribution.replace('-', '_')}-7.1.1.dist-info/METADATA"
        ).decode()
        assert "LicenseRef-Inno-Setup" in metadata
        assert "Jordan Russell" in metadata


def test_validate_tree_requires_license(tmp_path: Path) -> None:
    tree = make_tree(tmp_path)
    (tree / "license.txt").unlink()

    with pytest.raises(SystemExit, match="license.txt"):
        module.validate_tree(tree)


def test_editions_are_pinned_official_installers() -> None:
    assert module.TOOLCHAIN_VERSION == "7.1.1"
    assert module.EDITIONS["win_amd64"].installer_name == "innosetup-7.1.1-x64.exe"
    assert module.EDITIONS["win32"].installer_name == "innosetup-7.1.1-x86.exe"
    for edition in module.EDITIONS.values():
        assert edition.url.startswith("https://github.com/jrsoftware/issrc/releases/download/")
        assert len(edition.sha256) == 64
