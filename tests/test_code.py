import pytest

from inno.code import EVENT_FUNCTIONS, Code, CodeUnit, previous_version_check
from inno.errors import IssValidationError


def test_add_pascal_raw():
    code = Code()
    block = code.add_pascal("function InitializeSetup(): Boolean;\nbegin\n  Result := True;\nend;")
    assert "InitializeSetup" in block
    assert code.emit() == block


def test_add_pascal_rejects_empty():
    with pytest.raises(IssValidationError):
        Code().add_pascal("   \n  ")


def test_duplicate_event_function_rejected():
    code = Code()
    code.add_pascal("function InitializeSetup(): Boolean;\nbegin\n  Result := True;\nend;")
    with pytest.raises(IssValidationError):
        code.add_pascal("function InitializeSetup(): Boolean;\nbegin\n  Result := False;\nend;")


def test_duplicate_across_unit_and_raw():
    code = Code()
    unit = CodeUnit(name="u")
    unit.add_pascal("procedure CurStepChanged(CurStep: TSetupStep);\nbegin\nend;")
    code.add_unit(unit)
    with pytest.raises(IssValidationError):
        code.add_pascal("procedure CurStepChanged(CurStep: TSetupStep);\nbegin\nend;")


def test_distinct_routines_allowed():
    code = Code()
    code.add_pascal("function InitializeSetup(): Boolean;\nbegin\n  Result := True;\nend;")
    code.add_pascal("procedure CurStepChanged(CurStep: TSetupStep);\nbegin\nend;")
    assert "InitializeSetup" in code.emit()
    assert "CurStepChanged" in code.emit()


def test_event_registry_covers_setup_and_uninstall():
    assert "InitializeSetup" in EVENT_FUNCTIONS
    assert "InitializeUninstall" in EVENT_FUNCTIONS
    assert EVENT_FUNCTIONS["InitializeSetup"] == "function InitializeSetup(): Boolean;"


def test_previous_version_check_generates_vidownloader_shape():
    unit = previous_version_check(
        app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
        prompt="A previous version of ViDownloader is installed. Uninstall first?",
    )
    text = unit.blocks[0]
    assert "function InitializeSetup(): Boolean;" in text
    key = "RegQueryStringValue(HKLM, 'Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}_is1'"
    assert key in text
    assert (
        "MsgBox('A previous version of ViDownloader is installed. Uninstall first?', "
        "mbConfirmation, MB_YESNO) = IDYES" in text
    )
    assert "'/SILENT'" in text
    assert "ewWaitUntilTerminated" in text
    assert "Result := True;" in text


def test_previous_version_check_escapes_quotes():
    unit = previous_version_check(app_id="X", prompt="It's old. Remove?")
    assert "MsgBox('It''s old. Remove?', mbConfirmation" in unit.blocks[0]


def test_previous_version_check_requires_app_id():
    with pytest.raises(IssValidationError):
        previous_version_check(app_id="  ")
