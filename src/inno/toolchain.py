from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from importlib import metadata, resources
from pathlib import Path

from inno.errors import ToolchainNotFoundError

_BUNDLED_PACKAGES = (
    ("inno_toolchain_win_amd64", "bundled-win-amd64"),
    ("inno_toolchain_win32", "bundled-win32"),
)

_WELL_KNOWN = (
    Path("C:/Program Files/Inno Setup 7/ISCC.exe"),
    Path("C:/Program Files (x86)/Inno Setup 7/ISCC.exe"),
    Path("C:/Program Files/Inno Setup 6/ISCC.exe"),
    Path("C:/Program Files (x86)/Inno Setup 6/ISCC.exe"),
)

_VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")


@dataclass(frozen=True)
class Toolchain:
    iscc_path: Path
    version: str
    edition: str

    @classmethod
    def discover(cls) -> Toolchain:
        for finder in (cls._bundled, cls._from_env, cls._from_path, cls._well_known):
            found = finder()
            if found is not None:
                return found
        raise ToolchainNotFoundError(
            "No Inno Setup compiler found. Install the inno toolchain wheel "
            "(pip install inno), set INNO_SETUP_DIR, or add ISCC.exe to PATH. "
            "On Linux/macOS, compilation additionally requires Wine — see the "
            "cross-platform documentation."
        )

    @classmethod
    def _bundled(cls) -> Toolchain | None:
        for package, edition in _BUNDLED_PACKAGES:
            try:
                iscc = resources.files(package) / "ISCC.exe"
            except ModuleNotFoundError:
                continue
            if iscc.is_file():
                try:
                    version = metadata.version(package.replace("_", "-"))
                except metadata.PackageNotFoundError:
                    version = "unknown"
                return cls(iscc_path=Path(str(iscc)), version=version, edition=edition)
        return None

    @classmethod
    def _from_env(cls) -> Toolchain | None:
        root = os.environ.get("INNO_SETUP_DIR")
        if not root:
            return None
        iscc = Path(root) / "ISCC.exe"
        if iscc.is_file():
            return cls(iscc_path=iscc, version=cls._probe_version(iscc), edition="INNO_SETUP_DIR")
        return None

    @classmethod
    def _from_path(cls) -> Toolchain | None:
        found = shutil.which("iscc") or shutil.which("ISCC.exe")
        if found:
            iscc = Path(found)
            return cls(iscc_path=iscc, version=cls._probe_version(iscc), edition="PATH")
        return None

    @classmethod
    def _well_known(cls) -> Toolchain | None:
        for iscc in _WELL_KNOWN:
            if iscc.is_file():
                return cls(iscc_path=iscc, version=cls._probe_version(iscc), edition="well-known")
        return None

    @staticmethod
    def _probe_version(iscc: Path) -> str:
        try:
            proc = subprocess.run(
                [str(iscc), "--version"], capture_output=True, text=True, timeout=30, check=False
            )
        except (OSError, subprocess.SubprocessError):
            return "unknown"
        match = _VERSION_RE.search(proc.stdout)
        return match.group(0) if match else "unknown"

    @property
    def version_tuple(self) -> tuple[int, ...]:
        match = _VERSION_RE.search(self.version)
        if not match:
            return ()
        return tuple(int(g) for g in match.groups() if g is not None)

    @property
    def supports_jsonl(self) -> bool:
        return self.version_tuple >= (7, 1)
