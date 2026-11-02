from __future__ import annotations

from dataclasses import dataclass, field

from inno.errors import IssValidationError


class RawIspp(str):
    pass


def expr(code: str) -> RawIspp:
    if not code.strip():
        raise IssValidationError("ISPP expression must not be empty")
    return RawIspp(code)


def inline(name: str, prefix: str = "", suffix: str = "") -> RawIspp:
    if not name.strip():
        raise IssValidationError("ISPP define name must not be empty")
    return RawIspp(f"{prefix}{{#" + name + f"}}{suffix}")


def _quote_isp(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


@dataclass(kw_only=True)
class Define:
    name: str
    value: str | int | bool | RawIspp
    public: bool = False

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.name.replace("_", "").isalnum():
            raise IssValidationError(f"Invalid define name: {self.name!r}")

    def emit(self) -> str:
        value = self.value
        if isinstance(value, RawIspp):
            rendered = value
        elif isinstance(value, bool):
            rendered = "1" if value else "0"
        elif isinstance(value, int):
            rendered = str(value)
        else:
            rendered = _quote_isp(value)
        return f"#define {self.name} {rendered}"


@dataclass(kw_only=True)
class Undef:
    name: str

    def emit(self) -> str:
        return f"#undef {self.name}"


@dataclass(kw_only=True)
class Include:
    path: str

    def emit(self) -> str:
        return f"#include {_quote_isp(self.path)}"


@dataclass(kw_only=True)
class RawDirective:
    text: str

    def emit(self) -> str:
        return self.text


@dataclass(kw_only=True)
class Defines:
    entries: list[Define | Undef | Include | RawDirective] = field(default_factory=list)

    def add(
        self, entry: Define | Undef | Include | RawDirective
    ) -> Define | Undef | Include | RawDirective:
        self.entries.append(entry)
        return entry

    def from_app(self, name: str, version: str, publisher: str, url: str, exe_name: str) -> None:
        self.add(Define(name="MyAppName", value=name))
        self.add(Define(name="MyAppVersion", value=version))
        self.add(Define(name="MyAppPublisher", value=publisher))
        self.add(Define(name="MyAppURL", value=url))
        self.add(Define(name="MyAppExeName", value=exe_name))

    def emit(self) -> str:
        return "\n".join(entry.emit() for entry in self.entries)

    def __len__(self) -> int:
        return len(self.entries)
