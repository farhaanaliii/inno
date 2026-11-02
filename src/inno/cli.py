from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

from inno import __version__
from inno.compiler import Compiler
from inno.errors import InnoError
from inno.importer import import_iss
from inno.toolchain import Toolchain


def _parse_key_values(pairs: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for pair in pairs:
        name, separator, value = pair.partition("=")
        if not separator:
            raise InnoError(f"Expected Name=Value, got {pair!r}")
        result[name] = value
    return result


def _load_installer(path: Path):
    spec = importlib.util.spec_from_file_location("inno_project", path)
    if spec is None or spec.loader is None:
        raise InnoError(f"Cannot load project file: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    installer = getattr(module, "installer", None)
    if installer is None:
        raise InnoError(f"Project file {path} does not define 'installer'")
    return installer


def _cmd_build(args: argparse.Namespace) -> int:
    script = Path(args.script)
    if not script.is_file():
        print(f"error: file not found: {script}", file=sys.stderr)
        return 2
    defines = _parse_key_values(args.define)
    sign_tools = _parse_key_values(args.sign_tool)
    if len(sign_tools) > 1:
        print("error: at most one --sign-tool is supported", file=sys.stderr)
        return 2
    sign_tool = next(iter(sign_tools.items()), None)
    toolchain = Toolchain(iscc_path=Path(args.iscc_path)) if args.iscc_path else None
    compiler = Compiler(toolchain=toolchain)
    if script.suffix.lower() == ".py":
        installer = _load_installer(script)
        result = compiler.compile(
            installer,
            output_dir=args.output_dir,
            defines=defines,
            sign_tool=sign_tool,
            no_compression=args.no_compression,
            no_signing=args.no_signing,
        )
    else:
        result = compiler.compile(
            script,
            output_dir=args.output_dir,
            defines=defines,
            sign_tool=sign_tool,
            no_compression=args.no_compression,
            no_signing=args.no_signing,
        )
    for diag in result.diagnostics:
        location = ""
        if diag.file is not None:
            location = f" {diag.file}"
            if diag.line is not None:
                location += f":{diag.line}"
        print(f"{diag.severity.value}{location}: {diag.message}", file=sys.stderr)
    if result.success:
        print(f"Built {result.output_path} in {result.duration.total_seconds():.1f}s")
        return 0
    print("Build failed.", file=sys.stderr)
    return 1


def _cmd_validate(args: argparse.Namespace) -> int:
    script = Path(args.script)
    if not script.is_file():
        print(f"error: file not found: {script}", file=sys.stderr)
        return 2
    try:
        installer = import_iss(script)
        installer.validate()
    except InnoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"Structure OK: {len(installer.files)} file(s), "
        f"{len(installer.tasks)} task(s), {len(installer.run)} run entries."
    )
    try:
        toolchain = Toolchain(iscc_path=Path(args.iscc_path)) if args.iscc_path else None
        compiler = Compiler(toolchain=toolchain)
    except InnoError as exc:
        print(f"Preprocessor check skipped: {exc}")
        return 0
    try:
        compiler.preprocess(script)
    except InnoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print("Preprocessor OK.")
    return 0


def _cmd_inspect(args: argparse.Namespace) -> int:
    script = Path(args.script)
    if not script.is_file():
        print(f"error: file not found: {script}", file=sys.stderr)
        return 2
    try:
        installer = import_iss(script)
    except InnoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    setup = installer.setup
    print(f"App: {installer.app.name} {installer.app.version}")
    if setup is not None:
        print(f"Output: {setup.output_base_filename or '(default)'}")
        print(f"Compression: {setup.compression.value if setup.compression else '(default)'}")
    print(f"Defines: {len(installer.defines)}")
    print(
        f"Languages: {len(installer.languages)}  Tasks: {len(installer.tasks)}  "
        f"Components: {len(installer.components)}"
    )
    print(
        f"Files: {len(installer.files)}  Dirs: {len(installer.dirs)}  Icons: {len(installer.icons)}"
    )
    print(
        f"Registry: {len(installer.registry)}  INI: {len(installer.ini)}  Run: {len(installer.run)}"
    )
    routines = set()
    for unit in installer.code.units:
        routines |= unit.defined_routines()
    print(f"Code routines: {', '.join(sorted(routines)) or '(none)'}")
    return 0


def _cmd_version(args: argparse.Namespace) -> int:
    print(f"inno {__version__}")
    try:
        toolchain = Toolchain.discover()
    except InnoError as exc:
        print(f"toolchain: not found ({exc})")
        return 0
    print(f"toolchain: Inno Setup {toolchain.version} ({toolchain.edition})")
    print(f"ISCC: {toolchain.iscc_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="inno", description="Python SDK for Inno Setup 7")
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Compile a .iss script or Python project")
    build.add_argument("script", help=".iss file or .py project defining 'installer'")
    build.add_argument("-o", "--output-dir", default="dist")
    build.add_argument(
        "-d", "--define", action="append", default=[], help="ISPP define as Name=Value (repeatable)"
    )
    build.add_argument(
        "--sign-tool", action="append", default=[], help="Sign tool as name=command (at most one)"
    )
    build.add_argument("--no-compression", action="store_true")
    build.add_argument("--no-signing", action="store_true")
    build.add_argument(
        "--iscc-path", default=None, help="Use this ISCC.exe instead of the bundled toolchain"
    )
    build.set_defaults(func=_cmd_build)

    validate = sub.add_parser("validate", help="Validate a .iss script")
    validate.add_argument("script")
    validate.add_argument(
        "--iscc-path", default=None, help="Use this ISCC.exe instead of the bundled toolchain"
    )
    validate.set_defaults(func=_cmd_validate)

    inspect = sub.add_parser("inspect", help="Summarize a .iss script")
    inspect.add_argument("script")
    inspect.set_defaults(func=_cmd_inspect)

    version = sub.add_parser("version", help="Show versions")
    version.set_defaults(func=_cmd_version)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except InnoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
