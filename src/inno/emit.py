from __future__ import annotations

from dataclasses import fields
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any

from inno.defines import RawIspp

if TYPE_CHECKING:
    from inno.document import Installer

SETUP_OVERRIDES = {"time_stamps_in_utc": "TimeStampsInUTC"}


def _pascal_case(name: str) -> str:
    return "".join(part[:1].upper() + part[1:] for part in name.split("_"))


def _setup_directive_name(field_name: str) -> str:
    return SETUP_OVERRIDES.get(field_name, _pascal_case(field_name))


def _quote(value: str) -> str:
    if not value:
        return '""'
    if any(c in value for c in ' ;"\t'):
        return '"' + value.replace('"', '""') + '"'
    return value


def _format(value: Any) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, RawIspp):
        return str(value)
    if isinstance(value, Path):
        return _quote(str(value))
    if isinstance(value, int):
        return str(value)
    return _quote(str(value))


def _comment_lines(comment: str | None) -> list[str]:
    if not comment:
        return []
    return [f"; {line}" for line in comment.splitlines()]


def _emit_setup_value(value: Any) -> str | None:
    if value is None:
        return None
    return _format(value)


def _emit_setup(setup: Any) -> list[str]:
    lines = ["[Setup]"]
    lines.extend(_comment_lines(setup.comment))
    for f in fields(setup):
        if f.name == "comment":
            continue
        rendered = _emit_setup_value(getattr(setup, f.name))
        if rendered is not None:
            lines.append(f"{_setup_directive_name(f.name)}={rendered}")
    return lines


_PARAM_TABLES: dict[str, list[tuple[str, str]]] = {
    "languages": [
        ("name", "Name"),
        ("messages_file", "MessagesFile"),
        ("license_file", "LicenseFile"),
        ("info_before_file", "InfoBeforeFile"),
        ("info_after_file", "InfoAfterFile"),
    ],
    "types": [
        ("name", "Name"),
        ("description", "Description"),
        ("flags", "Flags"),
    ],
    "components": [
        ("name", "Name"),
        ("description", "Description"),
        ("types", "Types"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "tasks": [
        ("name", "Name"),
        ("description", "Description"),
        ("group_description", "GroupDescription"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "dirs": [
        ("name", "Name"),
        ("attribs", "Attribs"),
        ("permissions", "Permissions"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "files": [
        ("source", "Source"),
        ("dest_dir", "DestDir"),
        ("dest_name", "DestName"),
        ("excludes", "Excludes"),
        ("external_size", "ExternalSize"),
        ("attribs", "Attribs"),
        ("permissions", "Permissions"),
        ("file_hash", "Hash"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "icons": [
        ("name", "Name"),
        ("filename", "Filename"),
        ("parameters", "Parameters"),
        ("working_dir", "WorkingDir"),
        ("icon_filename", "IconFilename"),
        ("icon_index", "IconIndex"),
        ("comment_text", "Comment"),
        ("hot_key", "HotKey"),
        ("app_user_model_id", "AppUserModelID"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "ini": [
        ("filename", "Filename"),
        ("section", "Section"),
        ("key", "Key"),
        ("string", "String"),
        ("flags", "Flags"),
    ],
    "registry": [
        ("root", "Root"),
        ("subkey", "Subkey"),
        ("value_type", "ValueType"),
        ("value_name", "ValueName"),
        ("value_data", "ValueData"),
        ("permissions", "Permissions"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "run": [
        ("filename", "Filename"),
        ("parameters", "Parameters"),
        ("working_dir", "WorkingDir"),
        ("status_msg", "StatusMsg"),
        ("description", "Description"),
        ("run_once_id", "RunOnceId"),
        ("check", "Check"),
        ("components", "Components"),
        ("tasks", "Tasks"),
        ("languages", "Languages"),
        ("min_version", "MinVersion"),
        ("only_below_version", "OnlyBelowVersion"),
        ("flags", "Flags"),
    ],
    "delete": [("type", "Type"), ("name", "Name")],
}

_SECTION_HEADERS = {
    "languages": "[Languages]",
    "messages": "[Messages]",
    "custom_messages": "[CustomMessages]",
    "types": "[Types]",
    "components": "[Components]",
    "tasks": "[Tasks]",
    "dirs": "[Dirs]",
    "files": "[Files]",
    "icons": "[Icons]",
    "ini": "[INI]",
    "registry": "[Registry]",
    "install_delete": "[InstallDelete]",
    "uninstall_delete": "[UninstallDelete]",
    "run": "[Run]",
    "uninstall_run": "[UninstallRun]",
}


def _emit_entry(entry: Any, params: list[tuple[str, str]]) -> list[str]:
    lines = _comment_lines(entry.comment)
    parts: list[str] = []
    for attr, param in params:
        value = getattr(entry, attr)
        if value is None:
            continue
        if attr == "flags":
            joined = " ".join(sorted(value))
            if not joined:
                continue
            parts.append(f"{param}: {joined}")
            continue
        parts.append(f"{param}: {_format(value)}")
    lines.append("; ".join(parts))
    return lines


def _emit_collection(collection: Any, table_key: str, header: str) -> list[str]:
    items = list(collection)
    raw = list(collection.raw) if hasattr(collection, "raw") else []
    if not items and not raw:
        return []
    lines = [header]
    params = _PARAM_TABLES[table_key]
    for entry in items:
        lines.extend(_emit_entry(entry, params))
    lines.extend(raw)
    return lines


def _emit_messages(items: Any, header: str) -> list[str]:
    items = list(items)
    if not items:
        return []
    lines = [header]
    for entry in items:
        lines.extend(_comment_lines(entry.comment))
        lines.append(f"{entry.name}: {_format(entry.value)}")
    return lines


def emit(installer: Installer) -> str:
    sections: list[list[str]] = []

    if installer.header_comment:
        sections.append([f"; {line}" for line in installer.header_comment.splitlines()])

    if len(installer.defines) > 0:
        sections.append(installer.defines.emit().splitlines())

    setup_index = len(sections)
    sections.append(_emit_setup(installer.setup))

    order = [
        ("languages", "languages"),
        ("messages", "messages"),
        ("custom_messages", "messages"),
        ("types", "types"),
        ("components", "components"),
        ("tasks", "tasks"),
        ("dirs", "dirs"),
        ("files", "files"),
        ("icons", "icons"),
        ("ini", "ini"),
        ("registry", "registry"),
        ("install_delete", "delete"),
        ("uninstall_delete", "delete"),
        ("run", "run"),
        ("uninstall_run", "run"),
    ]
    for attr, table_key in order:
        collection = getattr(installer, attr)
        header = _SECTION_HEADERS[attr]
        if table_key == "messages":
            sections.append(_emit_messages(collection, header))
        else:
            sections.append(_emit_collection(collection, table_key, header))

    for raw in installer.raw_sections:
        sections.append(raw.strip("\n").splitlines())

    code_text = installer.code.emit()
    if code_text.strip():
        sections.append(["[Code]"] + code_text.splitlines())

    for raw_line in installer.raw_setup_lines:
        sections[setup_index].append(raw_line)

    body = "\r\n\r\n".join("\r\n".join(s) for s in sections if s)
    return body + "\r\n"
