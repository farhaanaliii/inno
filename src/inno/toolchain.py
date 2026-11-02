from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from importlib import metadata, resources
from pathlib import Path

from inno.errors import ToolchainNotFoundError

_BUNDLED_PACKAGES = (
    ("inno_toolchain_win_amd64", "bundled-win-amd64"),
    ("inno_toolchain_win32", "bundled-win32"),
)

_VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")


@dataclass(frozen=True)
class Toolchain:
    iscc_path: Path
    version: str = ""
    edition: str = "explicit"

    def __post_init__(self) -> None:
        if not self.version:
            object.__setattr__(self, "version", self._probe_version(self.iscc_path))

    @classmethod
    def discover(cls) -> Toolchain:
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
        raise ToolchainNotFoundError(
            "No bundled Inno Setup toolchain found. On Windows, install it with "
            "pip install inno-toolchain-win-amd64 (or inno-toolchain-win32). "
            "To use your own ISCC.exe (for example under Wine), pass "
            "Toolchain(iscc_path=...) explicitly."
        )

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
