from __future__ import annotations

import re
from dataclasses import fields
from pathlib import Path
from typing import Any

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
from inno.defines import Define, Defines, Include, RawDirective, RawIspp, Undef
from inno.document import Installer
from inno.emit import _PARAM_TABLES, _setup_directive_name
from inno.enums import (
    Compression,
    DeleteType,
    Privileges,
    RegistryRoot,
    RegistryValueType,
    SetupArchitecture,
    WizardStyle,
)
from inno.errors import IssValidationError
from inno.sections import (
    Component,
    DeleteEntry,
    Dir,
    File,
    Icon,
    IniEntry,
    Language,
    Message,
    RegistryValue,
    RunEntry,
    Task,
    Type,
)
from inno.setup import Setup

_SECTION_RE = re.compile(r"^\[(.+)\]$")
_DEFINE_RE = re.compile(r"^#define\s+(\w+)\s+(.*)$")
_UNDEF_RE = re.compile(r"^#undef\s+(\w+)\s*$")
_INCLUDE_RE = re.compile(r'^#include\s+"((?:[^"]|"")+)"\s*$')

_SETUP_BOOL_FIELDS = {
    "output",
    "disable_dir_page",
    "disable_program_group_page",
    "disable_ready_page",
    "disable_welcome_page",
    "changes_associations",
    "dir_exists_warning",
    "solid_compression",
    "lzma_use_separate_process",
    "disk_spanning",
    "merge_duplicate_files",
    "signed_uninstaller",
    "show_language_dialog",
    "terminal_services_aware",
    "restart_applications",
    "close_applications",
    "time_stamps_in_utc",
    "use_setup_ldr",
}
_SETUP_INT_FIELDS = {
    "compression_threads",
    "lzma_dictionary_size",
    "lzma_block_size",
    "lzma_num_fast_bytes",
    "lzma_algorithm",
    "disk_slice_size",
    "slices_per_disk",
    "reserve_bytes",
    "sign_tool_retry_count",
}
_SETUP_ENUM_FIELDS = {
    "compression": Compression,
    "privileges_required": Privileges,
    "wizard_style": WizardStyle,
    "setup_architecture": SetupArchitecture,
}

_SECTION_MODELS: dict[str, tuple[str, Any, str]] = {
    "languages": ("languages", Language, "languages"),
    "messages": ("messages", Message, "messages"),
    "custommessages": ("custom_messages", Message, "messages"),
    "types": ("types", Type, "types"),
    "components": ("components", Component, "components"),
    "tasks": ("tasks", Task, "tasks"),
    "dirs": ("dirs", Dir, "dirs"),
    "files": ("files", File, "files"),
    "icons": ("icons", Icon, "icons"),
    "ini": ("ini", IniEntry, "ini"),
    "registry": ("registry", RegistryValue, "registry"),
    "installdelete": ("install_delete", DeleteEntry, "delete"),
    "uninstalldelete": ("uninstall_delete", DeleteEntry, "delete"),
    "run": ("run", RunEntry, "run"),
    "uninstallrun": ("uninstall_run", RunEntry, "run"),
}

_MODEL_ENUM_FIELDS = {
    "root": RegistryRoot,
    "value_type": RegistryValueType,
    "type": DeleteType,
}
_MODEL_INT_FIELDS = {"icon_index", "external_size"}

_SETUP_REVERSE = {_setup_directive_name(f.name).lower(): f.name for f in fields(Setup)}

_REVERSE_TABLES = {
    key: {param.lower(): attr for attr, param in params} for key, params in _PARAM_TABLES.items()
}


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('""', '"')
    return value


def _split_params(line: str) -> list[str]:
    parts: list[str] = []
    current: list[str] = []
    in_quote = False
    i = 0
    while i < len(line):
        char = line[i]
        if char == '"':
            if in_quote and i + 1 < len(line) and line[i + 1] == '"':
                current.append('""')
                i += 2
                continue
            in_quote = not in_quote
            current.append(char)
        elif char == ";" and not in_quote:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
        i += 1
    parts.append("".join(current))
    return parts


def _parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in ("yes", "1", "true"):
        return True
    if normalized in ("no", "0", "false"):
        return False
    raise IssValidationError(f"Cannot parse boolean: {value!r}")


def _parse_enum(enum_cls: Any, value: str, context: str) -> Any:
    for member in enum_cls:
        if member.value.lower() == value.strip().lower():
            return member
    raise IssValidationError(f"{context}: unknown {enum_cls.__name__} value {value!r}")


def _parse_preprocessor(line: str, defines: Defines) -> None:
    define_match = _DEFINE_RE.match(line)
    if define_match:
        name, value = define_match.group(1), define_match.group(2).strip()
        if value.startswith('"'):
            defines.add(Define(name=name, value=_unquote(value)))
        else:
            defines.add(Define(name=name, value=RawIspp(value)))
        return
    undef_match = _UNDEF_RE.match(line)
    if undef_match:
        defines.add(Undef(name=undef_match.group(1)))
        return
    include_match = _INCLUDE_RE.match(line)
    if include_match:
        defines.add(Include(path=include_match.group(1).replace('""', '"')))
        return
    defines.add(RawDirective(text=line))


class _Importer:
    def __init__(self) -> None:
        self.defines = Defines()
        self.setup_kwargs: dict[str, Any] = {}
        self.setup_raw: list[str] = []
        self.setup_comments: list[str] = []
        self.app_kwargs: dict[str, str] = {}
        self.collections: dict[str, Any] = {
            "languages": Languages(),
            "messages": Messages(),
            "custom_messages": Messages(),
            "types": Types(),
            "components": Components(),
            "tasks": Tasks(),
            "dirs": Dirs(),
            "files": Files(),
            "icons": Icons(),
            "ini": IniEntries(),
            "registry": Registry(),
            "install_delete": DeleteEntries(),
            "uninstall_delete": DeleteEntries(),
            "run": RunEntries(),
            "uninstall_run": RunEntries(),
        }
        self.code = Code()
        self.raw_sections: list[str] = []
        self.header_comments: list[str] = []
        self._pending_comments: list[str] = []
        self._section: str | None = None
        self._code_lines: list[str] | None = None
        self._raw_section_lines: list[str] | None = None
        self._seen_content = False

    def feed_line(self, line: str) -> None:
        stripped = line.strip()
        if not stripped:
            return
        if self._code_lines is not None:
            section_match = _SECTION_RE.match(stripped)
            if section_match:
                self._end_code()
                self._start_section(section_match.group(1))
            else:
                self._code_lines.append(line.rstrip("\n"))
            return
        if self._raw_section_lines is not None:
            section_match = _SECTION_RE.match(stripped)
            if section_match:
                self._end_raw_section()
                self._start_section(section_match.group(1))
            else:
                self._raw_section_lines.append(line.rstrip("\n"))
            return
        if stripped.startswith(";"):
            self._pending_comments.append(stripped[1:].strip())
            return
        if stripped.startswith("#"):
            if not self._seen_content:
                self.header_comments.extend(self._pending_comments)
            self._pending_comments = []
            self._seen_content = True
            _parse_preprocessor(stripped, self.defines)
            return
        section_match = _SECTION_RE.match(stripped)
        if section_match:
            self._drain_pending_comments()
            self._start_section(section_match.group(1))
            return
        self._seen_content = True
        comment = "\n".join(self._pending_comments) or None
        self._pending_comments = []
        if self._section == "setup":
            self._feed_setup(stripped, comment)
        elif self._section in _SECTION_MODELS:
            self._feed_entry(stripped, comment)
        elif self._section == "__raw__":
            self._raw_section_lines.append(line.rstrip("\n"))

    def _drain_pending_comments(self) -> None:
        if not self._pending_comments:
            return
        text = "\n".join(self._pending_comments)
        self._pending_comments = []
        if self._section == "setup":
            self.setup_comments.append(text)
            return
        if self._section in _SECTION_MODELS:
            attr = _SECTION_MODELS[self._section][0]
            items = list(self.collections[attr])
            if items:
                last = items[-1]
                last.comment = (last.comment + "\n" + text) if last.comment else text

    def _start_section(self, name: str) -> None:
        normalized = name.strip().lower()
        if normalized == "setup":
            self._section = "setup"
        elif normalized == "code":
            self._section = "code"
            self._code_lines = []
        elif normalized in _SECTION_MODELS:
            self._section = normalized
        else:
            self._section = "__raw__"
            self._raw_section_lines = [f"[{name.strip()}]"]

    def _end_code(self) -> None:
        if self._code_lines:
            self.code.add_pascal("\n".join(self._code_lines))
        self._code_lines = None

    def _end_raw_section(self) -> None:
        if self._raw_section_lines:
            self.raw_sections.append("\n".join(self._raw_section_lines))
        self._raw_section_lines = None

    def _feed_setup(self, line: str, comment: str | None) -> None:
        if comment:
            self.setup_comments.append(comment)
        name, separator, value = line.partition("=")
        if not separator:
            self.setup_raw.append(line)
            return
        field_name = _SETUP_REVERSE.get(name.strip().lower())
        if field_name is None:
            self.setup_raw.append(line)
            return
        value = value.strip()
        if field_name in _SETUP_BOOL_FIELDS:
            parsed: Any = _parse_bool(value)
        elif field_name in _SETUP_INT_FIELDS:
            parsed = int(value)
        elif field_name in _SETUP_ENUM_FIELDS:
            parsed = _parse_enum(_SETUP_ENUM_FIELDS[field_name], value, "Setup")
        else:
            parsed = _unquote(value)
        self.setup_kwargs[field_name] = parsed
        if field_name == "app_name" and isinstance(parsed, str):
            self.app_kwargs["name"] = parsed
        elif field_name == "app_version" and isinstance(parsed, str):
            self.app_kwargs["version"] = parsed

    def _feed_entry(self, line: str, comment: str | None) -> None:
        attr, model, table_key = _SECTION_MODELS[self._section or ""]
        collection = self.collections[attr]
        reverse = _REVERSE_TABLES[table_key]
        kwargs: dict[str, Any] = {}
        if table_key == "messages":
            name, separator, value = line.partition(":")
            if not separator:
                collection.raw.append(line)
                return
            kwargs = {"name": name.strip(), "value": _unquote(value)}
        else:
            for part in _split_params(line):
                name, separator, value = part.partition(":")
                if not separator:
                    collection.raw.append(line)
                    return
                field_name = reverse.get(name.strip().lower())
                if field_name is None:
                    collection.raw.append(line)
                    return
                value = value.strip()
                if field_name == "flags":
                    kwargs[field_name] = _unquote(value).split()
                elif field_name in _MODEL_ENUM_FIELDS:
                    kwargs[field_name] = _parse_enum(
                        _MODEL_ENUM_FIELDS[field_name], _unquote(value), table_key
                    )
                elif field_name in _MODEL_INT_FIELDS:
                    kwargs[field_name] = int(_unquote(value))
                else:
                    kwargs[field_name] = _unquote(value)
        if comment:
            kwargs["comment"] = comment
        try:
            collection.add(model(**kwargs))
        except (IssValidationError, TypeError):
            collection.raw.append(line)

    def build(self) -> Installer:
        self._drain_pending_comments()
        if self._code_lines is not None:
            self._end_code()
        if self._raw_section_lines is not None:
            self._end_raw_section()
        if "app_name" not in self.setup_kwargs:
            raise IssValidationError("No [Setup] section with AppName found")
        if self.setup_comments and "comment" not in self.setup_kwargs:
            self.setup_kwargs["comment"] = "\n".join(self.setup_comments)
        app = App(
            name=self.app_kwargs.get("name", "Imported"),
            version=self.app_kwargs.get("version", "0.0.0"),
        )
        setup = Setup(**self.setup_kwargs)
        installer = Installer(
            app=app,
            setup=setup,
            defines=self.defines,
            code=self.code,
            raw_sections=self.raw_sections,
            raw_setup_lines=self.setup_raw,
        )
        for attr, collection in self.collections.items():
            setattr(installer, attr, collection)
        if self.header_comments:
            installer.header_comment = "\n".join(self.header_comments)
        return installer


def import_iss(path: str | Path) -> Installer:
    text = Path(path).read_text(encoding="utf-8-sig")
    importer = _Importer()
    for line in text.splitlines():
        importer.feed_line(line)
    return importer.build()
