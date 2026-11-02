from __future__ import annotations

import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from inno.app import App
from inno.code import Code
from inno.collections import (
    Components,
    DeleteEntries,
    Dirs,
    Files,
    Icons,
    IniEntries,
    Languages,
    Messages,
    Registry,
    RunEntries,
    Tasks,
    Types,
)
from inno.defines import Defines
from inno.errors import IssValidationError
from inno.setup import Setup

if TYPE_CHECKING:
    from inno.compiler import BuildResult, Compiler


@dataclass(kw_only=True)
class Installer:
    app: App
    setup: Setup | None = None
    defines: Defines = field(default_factory=Defines)
    languages: Languages = field(default_factory=Languages)
    messages: Messages = field(default_factory=Messages)
    custom_messages: Messages = field(default_factory=Messages)
    types: Types = field(default_factory=Types)
    components: Components = field(default_factory=Components)
    tasks: Tasks = field(default_factory=Tasks)
    dirs: Dirs = field(default_factory=Dirs)
    files: Files = field(default_factory=Files)
    icons: Icons = field(default_factory=Icons)
    ini: IniEntries = field(default_factory=IniEntries)
    registry: Registry = field(default_factory=Registry)
    install_delete: DeleteEntries = field(default_factory=DeleteEntries)
    uninstall_delete: DeleteEntries = field(default_factory=DeleteEntries)
    run: RunEntries = field(default_factory=RunEntries)
    uninstall_run: RunEntries = field(default_factory=RunEntries)
    code: Code = field(default_factory=Code)
    raw_setup_lines: list[str] = field(default_factory=list)
    raw_sections: list[str] = field(default_factory=list)
    header_comment: str | None = None

    def validate(self) -> None:
        if self.setup is None:
            raise IssValidationError("Installer.setup is not set")
        if len(self.files) == 0 and not self.files.raw:
            raise IssValidationError("Installer has no files")

    def to_iss(self) -> str:
        from inno.emit import emit

        self.validate()
        return emit(self)

    def generate(self, path: str | Path) -> Path:
        from inno.emit import emit

        self.validate()
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(emit(self), encoding="utf-8")
        tmp.replace(target)
        return target

    def build(
        self,
        output_dir: str | Path,
        *,
        defines: dict[str, str] | None = None,
        timeout: float = 600,
        keep_temp: bool = False,
        compiler: Compiler | None = None,
    ) -> BuildResult:
        if compiler is None:
            from inno.compiler import Compiler as CompilerClass

            compiler = CompilerClass()
        if keep_temp:
            tmpdir = tempfile.mkdtemp(prefix="inno-")
            script = self.generate(Path(tmpdir) / "installer.iss")
            return compiler.compile(script, output_dir=output_dir, defines=defines, timeout=timeout)
        with tempfile.TemporaryDirectory(prefix="inno-") as tmpdir:
            script = self.generate(Path(tmpdir) / "installer.iss")
            return compiler.compile(script, output_dir=output_dir, defines=defines, timeout=timeout)
