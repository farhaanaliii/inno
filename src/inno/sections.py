from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from inno.enums import DeleteType, RegistryRoot, RegistryValueType
from inno.errors import IssValidationError

FILE_FLAGS = frozenset(
    {
        "allowunsafefiles",
        "comparetimestamp",
        "comparetimestampalso",
        "confirmoverwrite",
        "createallsubdirs",
        "deleteafterinstall",
        "dontcopy",
        "dontverifychecksum",
        "external",
        "fontisnttruetype",
        "ignoreversion",
        "isreadme",
        "onlyifdestfileexists",
        "onlyifdoesntexist",
        "overwritereadonly",
        "promptifolder",
        "recursesubdirs",
        "regserver",
        "regtypelib",
        "restartreplace",
        "replacesameversion",
        "sharedfile",
        "sign",
        "signonce",
        "skipifsourcedoesntexist",
        "sortfilesbyextension",
        "touch",
        "uninsremovereadonly",
        "uninsrestartdelete",
        "uninsneveruninstall",
        "32bit",
        "64bit",
        "nocompression",
        "noencryption",
        "noregerror",
        "setntfscompression",
        "setarchiveasversioninfo",
        "gacinstall",
    }
)

DIR_FLAGS = frozenset({"deleteafterinstall", "uninsalwaysuninstall", "uninsneveruninstall"})

ICON_FLAGS = frozenset(
    {
        "closeonexit",
        "createonlyiffileexists",
        "dontcloseonexit",
        "excludefromshowinnewinstall",
        "preventpinning",
        "runmaximized",
        "runminimized",
        "uninsneveruninstall",
        "useapppaths",
    }
)

TASK_FLAGS = frozenset({"checkedonce", "dontinheritcheck", "exclusive", "restart", "unchecked"})

COMPONENT_FLAGS = frozenset(
    {"exclusive", "fixed", "disablenouninstallwarning", "dontinheritcheck", "restart"}
)

TYPE_FLAGS = frozenset({"iscustom"})

REGISTRY_FLAGS = frozenset(
    {
        "createvalueifdoesntexist",
        "deletekey",
        "deletevalue",
        "dontcreatekey",
        "preservestringtype",
        "noerror",
        "uninsclearvalue",
        "uninsdeletekey",
        "uninsdeletekeyifempty",
        "uninsdeletevalue",
    }
)

INI_FLAGS = frozenset(
    {
        "createkeyifdoesntexist",
        "uninsdeleteentry",
        "uninsdeletesection",
        "uninsdeletesectionifempty",
    }
)

RUN_FLAGS = frozenset(
    {
        "hidewizard",
        "nowait",
        "postinstall",
        "runasoriginaluser",
        "runhidden",
        "runmaximized",
        "runminimized",
        "shellexec",
        "skipifdoesntexist",
        "skipifnotsilent",
        "skipifsilent",
        "unchecked",
        "waituntilidle",
        "waituntilterminated",
        "logoutput",
    }
)


@dataclass(kw_only=True)
class Conditioned:
    check: str | None = None
    components: str | None = None
    tasks: str | None = None
    languages: str | None = None
    min_version: str | None = None
    only_below_version: str | None = None


@dataclass(kw_only=True)
class Commented:
    comment: str | None = None


@dataclass(kw_only=True)
class Flaggable:
    flags: frozenset[str] = frozenset()
    allowed_flags: ClassVar[frozenset[str]] = frozenset()


def _require_nonempty(value: str | None, field_name: str, owner: str) -> None:
    if not value or not value.strip():
        raise IssValidationError(f"{owner} requires {field_name}")


def _normalize_flags(entry: Flaggable) -> None:
    flags = entry.flags
    if isinstance(flags, str):
        flags = frozenset([flags])
    else:
        flags = frozenset(flags)
    unknown = sorted(set(flags) - entry.allowed_flags)
    if unknown:
        raise IssValidationError(f"{type(entry).__name__} has unknown flags: {', '.join(unknown)}")
    entry.flags = flags


@dataclass(kw_only=True)
class Language(Commented):
    name: str
    messages_file: str
    license_file: str | None = None
    info_before_file: str | None = None
    info_after_file: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Language")
        _require_nonempty(self.messages_file, "messages_file", "Language")


@dataclass(kw_only=True)
class Message(Commented):
    name: str
    value: str

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Message")


@dataclass(kw_only=True)
class Type(Flaggable, Commented):
    allowed_flags: ClassVar[frozenset[str]] = TYPE_FLAGS
    name: str
    description: str

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Type")
        _require_nonempty(self.description, "description", "Type")
        _normalize_flags(self)


@dataclass(kw_only=True)
class Component(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = COMPONENT_FLAGS
    name: str
    description: str
    types: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Component")
        _require_nonempty(self.description, "description", "Component")
        _normalize_flags(self)


@dataclass(kw_only=True)
class Task(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = TASK_FLAGS
    name: str
    description: str
    group_description: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Task")
        _require_nonempty(self.description, "description", "Task")
        _normalize_flags(self)


@dataclass(kw_only=True)
class File(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = FILE_FLAGS
    source: Path
    dest_dir: str
    dest_name: str | None = None
    excludes: str | None = None
    attribs: str | None = None
    permissions: str | None = None
    external_size: int | None = None
    file_hash: str | None = None

    def __post_init__(self) -> None:
        self.source = Path(self.source)
        if not str(self.source).strip() or str(self.source) == ".":
            raise IssValidationError("File requires source")
        _require_nonempty(self.dest_dir, "dest_dir", "File")
        _normalize_flags(self)


@dataclass(kw_only=True)
class Dir(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = DIR_FLAGS
    name: str
    attribs: str | None = None
    permissions: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Dir")
        _normalize_flags(self)


@dataclass(kw_only=True)
class Icon(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = ICON_FLAGS
    name: str
    filename: str
    parameters: str | None = None
    working_dir: str | None = None
    icon_filename: str | None = None
    icon_index: int | None = None
    hot_key: str | None = None
    comment_text: str | None = None
    app_user_model_id: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "Icon")
        _require_nonempty(self.filename, "filename", "Icon")
        _normalize_flags(self)


@dataclass(kw_only=True)
class IniEntry(Flaggable, Commented):
    allowed_flags: ClassVar[frozenset[str]] = INI_FLAGS
    filename: str
    section: str
    key: str = ""
    string: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.filename, "filename", "IniEntry")
        _require_nonempty(self.section, "section", "IniEntry")
        _normalize_flags(self)


@dataclass(kw_only=True)
class RegistryValue(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = REGISTRY_FLAGS
    root: RegistryRoot
    subkey: str
    value_type: RegistryValueType = RegistryValueType.STRING
    value_name: str | None = None
    value_data: str | None = None
    permissions: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.subkey, "subkey", "RegistryValue")
        _normalize_flags(self)


@dataclass(kw_only=True)
class RunEntry(Flaggable, Conditioned, Commented):
    allowed_flags: ClassVar[frozenset[str]] = RUN_FLAGS
    filename: str
    parameters: str | None = None
    working_dir: str | None = None
    status_msg: str | None = None
    description: str | None = None
    run_once_id: str | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.filename, "filename", "RunEntry")
        _normalize_flags(self)


@dataclass(kw_only=True)
class DeleteEntry(Commented):
    type: DeleteType
    name: str

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name", "DeleteEntry")
