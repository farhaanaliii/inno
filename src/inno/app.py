from __future__ import annotations

from dataclasses import dataclass

from inno.errors import IssValidationError


@dataclass(kw_only=True)
class App:
    name: str
    version: str
    publisher: str = ""
    app_id: str = ""
    website: str = ""
    copyright: str = ""
    exe_name: str = ""

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise IssValidationError("App requires name")
        if not self.version.strip():
            raise IssValidationError("App requires version")
