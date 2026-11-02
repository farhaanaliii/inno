from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from inno.enums import Severity
from inno.errors import CompileError, PreprocessError
from inno.toolchain import Toolchain

_HEADER_RE = re.compile(r"^(Error|Warning)(?: on line (\d+))?(?: in ([^:]+))?:\s*(.*)$")
_COLUMN_RE = re.compile(r"^Column (\d+):\s*(.*)$", re.DOTALL)
_SUCCESS_RE = re.compile(r"Resulting Setup program filename is:\s*\r?\n(.+?)\s*$", re.MULTILINE)
_STOP_LINES = {"", "Compile aborted."}


@dataclass(frozen=True)
class Diagnostic:
    severity: Severity
    message: str
    file: Path | None
    line: int | None
    column: int | None
    raw: str


@dataclass
class BuildResult:
    success: bool
    output_path: Path | None
    duration: timedelta
    diagnostics: list[Diagnostic] = field(default_factory=list)
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0

    @property
    def errors(self) -> list[Diagnostic]:
        return [d for d in self.diagnostics if d.severity is Severity.ERROR]

    @property
    def warnings(self) -> list[Diagnostic]:
        return [d for d in self.diagnostics if d.severity is Severity.WARNING]


def parse_text_diagnostics(output: str) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    lines = output.splitlines()
    i = 0
    while i < len(lines):
        match = _HEADER_RE.match(lines[i])
        if not match:
            i += 1
            continue
        raw_lines = [lines[i]]
        chunks = [match.group(4)]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip() not in _STOP_LINES
            and not _HEADER_RE.match(lines[i])
        ):
            chunks.append(lines[i])
            raw_lines.append(lines[i])
            i += 1
        message = " ".join(c.strip() for c in chunks if c.strip())
        column: int | None = None
        column_match = _COLUMN_RE.match(message)
        if column_match:
            column = int(column_match.group(1))
            message = column_match.group(2).strip()
        diagnostics.append(
            Diagnostic(
                severity=Severity.ERROR if match.group(1) == "Error" else Severity.WARNING,
                message=message,
                file=Path(match.group(3)) if match.group(3) else None,
                line=int(match.group(2)) if match.group(2) else None,
                column=column,
                raw="\n".join(raw_lines),
            )
        )
    return diagnostics


def parse_jsonl_diagnostics(stderr: str) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    for line in stderr.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict) or "message" not in obj:
            continue
        severity = {"error": Severity.ERROR, "warning": Severity.WARNING}.get(
            obj.get("severity"), Severity.INFO
        )
        diagnostics.append(
            Diagnostic(
                severity=severity,
                message=str(obj["message"]),
                file=Path(obj["filename"]) if obj.get("filename") else None,
                line=int(obj["line"]) if obj.get("line") else None,
                column=None,
                raw=line,
            )
        )
    return diagnostics


def _find_output_path(stdout: str, output_dir: Path | None) -> Path | None:
    match = _SUCCESS_RE.search(stdout)
    if match:
        candidate = Path(match.group(1).strip())
        if candidate.is_file():
            return candidate
    if output_dir is not None:
        built = sorted(output_dir.glob("*.exe"), key=lambda p: p.stat().st_mtime, reverse=True)
        if built:
            return built[0]
    return None


class Compiler:
    def __init__(self, toolchain: Toolchain | None = None) -> None:
        self.toolchain = toolchain if toolchain is not None else Toolchain.discover()

    def _run(
        self, argv: list[str], timeout: float, cwd: Path | None, env: dict[str, str] | None
    ) -> tuple[int, str, str, timedelta]:
        start = datetime.now()
        proc = subprocess.Popen(
            [str(self.toolchain.iscc_path)] + argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
            env=env,
            start_new_session=True,
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, 15)
            except (OSError, AttributeError):
                proc.kill()
            stdout, stderr = proc.communicate()
            raise
        duration = datetime.now() - start
        return proc.returncode, stdout, stderr, duration

    def compile(
        self,
        script: str | Path | Any,
        *,
        output_dir: str | Path | None = None,
        defines: dict[str, str] | None = None,
        sign_tool: tuple[str, str] | None = None,
        no_compression: bool = False,
        no_signing: bool = False,
        timeout: float = 600,
        cwd: str | Path | None = None,
        env: dict[str, str] | None = None,
    ) -> BuildResult:
        tmpdir = None
        if hasattr(script, "to_iss"):
            tmpdir = tempfile.TemporaryDirectory(prefix="inno-")
            script_path = Path(tmpdir.name) / "installer.iss"
            script_path.write_text(script.to_iss(), encoding="utf-8")
        else:
            script_path = Path(script)
        try:
            return self._compile_path(
                script_path,
                output_dir=output_dir,
                defines=defines,
                sign_tool=sign_tool,
                no_compression=no_compression,
                no_signing=no_signing,
                timeout=timeout,
                cwd=cwd,
                env=env,
            )
        finally:
            if tmpdir is not None:
                tmpdir.cleanup()

    def _compile_path(
        self,
        script: Path,
        *,
        output_dir: str | Path | None,
        defines: dict[str, str] | None,
        sign_tool: tuple[str, str] | None,
        no_compression: bool,
        no_signing: bool,
        timeout: float,
        cwd: str | Path | None,
        env: dict[str, str] | None,
    ) -> BuildResult:
        argv = []
        use_jsonl = self.toolchain.supports_jsonl
        if use_jsonl:
            argv.append("--messages-jsonl")
        if output_dir is not None:
            argv.append(f"--output-dir={output_dir}")
        for name, value in (defines or {}).items():
            argv.append(f"/d{name}={value}")
        if sign_tool is not None:
            argv.append(f"/S{sign_tool[0]}={sign_tool[1]}")
        if no_compression:
            argv.append("--no-compression")
        if no_signing:
            argv.append("--no-signing")
        argv.append(str(script))
        try:
            returncode, stdout, stderr, duration = self._run(
                argv, timeout, Path(cwd) if cwd else None, env
            )
        except subprocess.TimeoutExpired:
            return BuildResult(
                success=False,
                output_path=None,
                duration=timedelta(seconds=timeout),
                diagnostics=[
                    Diagnostic(
                        Severity.ERROR,
                        f"Compilation timed out after {timeout:g} seconds",
                        None,
                        None,
                        None,
                        "",
                    )
                ],
                returncode=-1,
            )
        if use_jsonl:
            diagnostics = parse_jsonl_diagnostics(stderr)
        else:
            diagnostics = parse_text_diagnostics(stdout + "\n" + stderr)
        out_dir = Path(output_dir) if output_dir else None
        result = BuildResult(
            success=returncode == 0,
            output_path=_find_output_path(stdout, out_dir) if returncode == 0 else None,
            duration=duration,
            diagnostics=diagnostics,
            stdout=stdout,
            stderr=stderr,
            returncode=returncode,
        )
        return result

    def compile_or_raise(self, *args: Any, **kwargs: Any) -> BuildResult:
        result = self.compile(*args, **kwargs)
        if not result.success:
            messages = "; ".join(d.message for d in result.errors) or "compilation failed"
            raise CompileError(f"ISCC failed: {messages}", result)
        return result

    def preprocess(self, script: str | Path, *, timeout: float = 60) -> str:
        returncode, stdout, stderr, _ = self._run(
            ["--preprocess", str(script)], timeout, None, None
        )
        if returncode != 0:
            raise PreprocessError(
                "ISCC preprocessing failed", tuple(parse_text_diagnostics(stdout + "\n" + stderr))
            )
        return stdout
