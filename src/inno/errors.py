from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from inno.compiler import BuildResult, Diagnostic


class InnoError(Exception):
    pass


class IssValidationError(InnoError):
    pass


class ToolchainNotFoundError(InnoError):
    pass


class ToolchainVersionError(InnoError):
    pass


class PreprocessError(InnoError):
    def __init__(self, message: str, diagnostics: tuple[Diagnostic, ...] = ()) -> None:
        super().__init__(message)
        self.diagnostics = diagnostics


class CompileError(InnoError):
    def __init__(self, message: str, result: BuildResult) -> None:
        super().__init__(message)
        self.result = result


class SignError(InnoError):
    pass
