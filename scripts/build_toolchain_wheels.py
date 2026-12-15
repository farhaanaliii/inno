from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import subprocess
import sys
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

TOOLCHAIN_VERSION = "7.1.1"
RELEASE_TAG = "is-7_1_1"


@dataclass(frozen=True)
class Edition:
    key: str
    distribution: str
    package: str
    platform_tag: str
    installer_name: str
    sha256: str

    @property
    def url(self) -> str:
        return (
            "https://github.com/jrsoftware/issrc/releases/download/"
            f"{RELEASE_TAG}/{self.installer_name}"
        )


EDITIONS = {
    "win_amd64": Edition(
        key="win_amd64",
        distribution="inno-toolchain-win-amd64",
        package="inno_toolchain_win_amd64",
        platform_tag="win_amd64",
        installer_name="innosetup-7.1.1-x64.exe",
        sha256="8a5a6711c3766a6e5fb74f280ba0e3551e719ce94538d901fdbd1f8f9920b3f0",
    ),
    "win32": Edition(
        key="win32",
        distribution="inno-toolchain-win32",
        package="inno_toolchain_win32",
        platform_tag="win32",
        installer_name="innosetup-7.1.1-x86.exe",
        sha256="03446e46f5da932e408881168c01afc59cc667cb5bc927d839c5526ace5cc0d3",
    ),
}

REQUIRED_FILES = ("ISCC.exe", "ISCmplr.dll", "license.txt")
EXCLUDED_NAMES = {"compil32.exe", "iside.exe"}
EXCLUDED_PREFIXES = ("unins",)
EXCLUDED_DIRS = {"examples"}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download_installer(edition: Edition, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(edition.url) as response:
        data = response.read()
    actual = _sha256(data)
    if actual != edition.sha256:
        raise SystemExit(
            f"Checksum mismatch for {edition.installer_name}: expected {edition.sha256}, got {actual}"
        )
    destination.write_bytes(data)
    return destination


def install_silently(installer: Path, tree: Path) -> Path:
    if sys.platform != "win32":
        raise SystemExit(
            "Silent install of the official Inno Setup installer needs Windows. "
            "On other systems pass --tree-dir with an already installed tree."
        )
    tree.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(installer),
            "/VERYSILENT",
            "/SUPPRESSMSGBOXES",
            "/NORESTART",
            "/SP-",
            "/CURRENTUSER",
            f"/DIR={tree.resolve()}",
        ],
        check=True,
    )
    return tree


def _find_case_insensitive(tree: Path, name: str) -> Path | None:
    for path in tree.iterdir():
        if path.is_file() and path.name.lower() == name.lower():
            return path
    return None


def validate_tree(tree: Path) -> None:
    missing = [name for name in REQUIRED_FILES if _find_case_insensitive(tree, name) is None]
    if missing:
        raise SystemExit(f"Toolchain tree {tree} is missing required files: {', '.join(missing)}")


def _included_files(tree: Path) -> list[Path]:
    files: list[Path] = []

    for path in sorted(tree.rglob("*")):
        if not path.is_file():
            continue

        relative = path.relative_to(tree)
        if any(part.lower() in EXCLUDED_DIRS for part in relative.parts[:-1]):
            continue
        if path.name.lower() in EXCLUDED_NAMES:
            continue
        if path.name.lower().startswith(EXCLUDED_PREFIXES):
            continue

        files.append(path)

    return files


def _record_hash(data: bytes) -> str:
    digest = hashlib.sha256(data).digest()
    return "sha256=" + base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def build_wheel(edition: Edition, tree: Path, output_dir: Path) -> Path:
    validate_tree(tree)
    output_dir.mkdir(parents=True, exist_ok=True)
    dist_info = f"{edition.distribution.replace('-', '_')}-{TOOLCHAIN_VERSION}.dist-info"
    wheel_name = (
        f"{edition.distribution.replace('-', '_')}-{TOOLCHAIN_VERSION}"
        f"-py3-none-{edition.platform_tag}.whl"
    )
    wheel_path = output_dir / wheel_name

    metadata = "\n".join(
        [
            "Metadata-Version: 2.1",
            f"Name: {edition.distribution}",
            f"Version: {TOOLCHAIN_VERSION}",
            "Summary: Unmodified Inno Setup toolchain binaries for the inno Python SDK",
            "License: LicenseRef-Inno-Setup",
            "Requires-Python: >=3.10",
            "",
            (
                "This wheel redistributes the unmodified official Inno Setup "
                f"{TOOLCHAIN_VERSION} ({edition.key}) tree, including license.txt. "
                "Inno Setup is by Jordan Russell and Martijn Laan. "
                "This package is not affiliated with or endorsed by them."
            ),
            "",
        ]
    ).encode()
    wheel_meta = "\n".join(
        [
            "Wheel-Version: 1.0",
            "Generator: inno build_toolchain_wheels",
            "Root-Is-Purelib: false",
            f"Tag: py3-none-{edition.platform_tag}",
            "",
        ]
    ).encode()
    init_py = b'"""Bundled unmodified Inno Setup toolchain binaries."""\n'

    entries: list[tuple[str, bytes]] = [(f"{edition.package}/__init__.py", init_py)]

    for path in _included_files(tree):
        relative = path.relative_to(tree).as_posix()
        entries.append((f"{edition.package}/{relative}", path.read_bytes()))

    entries.append((f"{dist_info}/METADATA", metadata))
    entries.append((f"{dist_info}/WHEEL", wheel_meta))

    record_rows = [[name, _record_hash(data), str(len(data))] for name, data in entries]
    record_rows.append([f"{dist_info}/RECORD", "", ""])
    record_buffer = io.StringIO()
    csv.writer(record_buffer, lineterminator="\n").writerows(record_rows)
    entries.append((f"{dist_info}/RECORD", record_buffer.getvalue().encode()))

    with zipfile.ZipFile(wheel_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, data in entries:
            zf.writestr(name, data)

    return wheel_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build inno toolchain wheels")
    parser.add_argument("--edition", choices=[*EDITIONS, "both"], default="both")
    parser.add_argument("--out", type=Path, default=Path("dist-toolchain"))
    parser.add_argument("--work-dir", type=Path, default=Path("build/toolchain"))
    parser.add_argument(
        "--tree-dir",
        type=Path,
        help="Already installed Inno Setup tree. Only valid with a single --edition.",
    )
    args = parser.parse_args(argv)

    keys = list(EDITIONS) if args.edition == "both" else [args.edition]
    if args.tree_dir is not None and len(keys) != 1:
        parser.error("--tree-dir needs a single --edition")

    for key in keys:
        edition = EDITIONS[key]
        if args.tree_dir is not None:
            tree = args.tree_dir
        else:
            installer = download_installer(
                edition, args.work_dir / "downloads" / edition.installer_name
            )
            tree = install_silently(installer, args.work_dir / key)
        wheel = build_wheel(edition, tree, args.out)
        print(f"{wheel} ({wheel.stat().st_size} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
