from pathlib import Path

import pytest

from inno.enums import DeleteType, RegistryRoot, RegistryValueType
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


def test_task_valid():
    t = Task(
        name="desktopicon",
        description="{cm:CreateDesktopIcon}",
        group_description="{cm:AdditionalIcons}",
        flags=["unchecked"],
    )
    assert t.flags == frozenset({"unchecked"})
    assert t.check is None


def test_task_rejects_unknown_flag():
    with pytest.raises(IssValidationError):
        Task(name="x", description="y", flags=["bogus"])


def test_task_rejects_empty_name():
    with pytest.raises(IssValidationError):
        Task(name="  ", description="y")


def test_bare_string_flag_is_single_flag():
    t = Task(name="x", description="y", flags="unchecked")
    assert t.flags == frozenset({"unchecked"})


def test_file_normalizes_source_to_path():
    f = File(source="build/app.exe", dest_dir="{app}")
    assert f.source == Path("build/app.exe")


def test_file_requires_source_and_dest():
    with pytest.raises(IssValidationError):
        File(source="", dest_dir="{app}")
    with pytest.raises(IssValidationError):
        File(source="a.exe", dest_dir=" ")


def test_file_flag_set():
    f = File(
        source="a/*",
        dest_dir="{app}",
        flags=["ignoreversion", "recursesubdirs", "createallsubdirs"],
    )
    assert f.flags == frozenset({"ignoreversion", "recursesubdirs", "createallsubdirs"})


def test_registry_value_defaults():
    r = RegistryValue(root=RegistryRoot.HKLM, subkey=r"SOFTWARE\Acme")
    assert r.value_type is RegistryValueType.STRING
    assert r.value_name is None


def test_registry_value_rejects_bad_flag():
    with pytest.raises(IssValidationError):
        RegistryValue(root=RegistryRoot.HKLM, subkey="S", flags=["postinstall"])


def test_run_entry():
    r = RunEntry(
        filename="powershell.exe",
        parameters="-NoProfile",
        flags=["runhidden", "waituntilterminated"],
        tasks="defenderexclusion",
    )
    assert r.tasks == "defenderexclusion"
    assert "runhidden" in r.flags


def test_icon_and_dir():
    i = Icon(name=r"{autodesktop}\App", filename="{app}\\app.exe", tasks="desktopicon")
    assert i.filename == "{app}\\app.exe"
    d = Dir(name="{app}\\data", permissions="users-modify")
    assert d.permissions == "users-modify"


def test_language_message_type_component():
    lang = Language(name="english", messages_file="compiler:Default.isl")
    assert lang.messages_file == "compiler:Default.isl"
    m = Message(name="Welcome", value="Hi")
    assert m.value == "Hi"
    tp = Type(name="full", description="Full install", flags=["iscustom"])
    assert tp.flags == frozenset({"iscustom"})
    c = Component(name="core", description="Core files", flags=["fixed"])
    assert c.types is None


def test_ini_and_delete():
    e = IniEntry(filename="{app}\\app.ini", section="Settings", key="Lang", string="en")
    assert e.key == "Lang"
    d = DeleteEntry(type=DeleteType.FILESANDORDIRS, name="{app}\\temp")
    assert d.type is DeleteType.FILESANDORDIRS


def test_conditioned_fields_available():
    f = File(
        source="a.exe", dest_dir="{app}", check="IsAdmin", components="core", min_version="10.0"
    )
    assert f.check == "IsAdmin"
    assert f.min_version == "10.0"
