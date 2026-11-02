from pathlib import Path

import pytest

from inno.defines import Define, RawIspp
from inno.errors import IssValidationError
from inno.importer import import_iss

CORPUS = Path(__file__).parent / "corpus" / "vidownloader.iss.template"


def test_import_vidownloader_structure():
    installer = import_iss(CORPUS)
    assert installer.app.name == "{#MyAppName}"
    assert len(installer.defines) == 8
    assert installer.setup is not None
    assert installer.setup.app_id == "{{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}"
    assert installer.setup.disable_dir_page is True
    assert installer.setup.output_base_filename == "ViDownloader-v2.28.0-Setup"
    assert len(installer.languages) == 1
    assert len(installer.tasks) == 2
    assert len(installer.files) == 2
    assert len(installer.icons) == 2
    assert len(installer.run) == 2
    assert "InitializeSetup" in installer.code.emit()


def test_import_defines_expressions():
    installer = import_iss(CORPUS)
    by_name = {e.name: e for e in installer.defines.entries if isinstance(e, Define)}
    assert by_name["MyAppName"].value == "ViDownloader"
    assert isinstance(by_name["MyAppAssocName"].value, RawIspp)
    assert by_name["MyAppAssocName"].value == 'MyAppName + " File"'


def test_import_enums_and_flags():
    installer = import_iss(CORPUS)
    assert installer.setup is not None
    assert installer.setup.compression is not None
    assert installer.setup.compression.value == "lzma2/max"
    tasks = list(installer.tasks)
    assert tasks[0].flags == frozenset({"unchecked"})
    assert tasks[1].name == "defenderexclusion"
    files = list(installer.files)
    assert files[1].flags == frozenset({"ignoreversion", "recursesubdirs", "createallsubdirs"})


def test_import_run_entry_quoting():
    installer = import_iss(CORPUS)
    run = list(installer.run)
    assert "Add-MpPreference" in (run[0].parameters or "")
    assert run[0].tasks == "defenderexclusion"
    assert "{cm:LaunchProgram," in (run[1].description or "")


def test_import_comments_preserved():
    installer = import_iss(CORPUS)
    assert installer.header_comment is not None
    assert "ViDownloader" in installer.header_comment
    run = list(installer.run)
    assert run[0].comment is not None
    assert "Defender" in run[0].comment


def test_round_trip_is_idempotent():
    first = import_iss(CORPUS).to_iss()
    second_path = Path(str(CORPUS) + ".roundtrip")
    second_path.write_text(first, encoding="utf-8")
    try:
        second = import_iss(second_path).to_iss()
    finally:
        second_path.unlink()
    assert first == second


def test_round_trip_keeps_key_content():
    iss = import_iss(CORPUS).to_iss()
    assert "AppId={{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}" in iss
    assert "Compression=lzma2/max" in iss
    assert "MsgBox(" in iss
    assert 'MyAppAssocName MyAppName + " File"' in iss
    assert "Flags: unchecked" in iss


def test_unknown_entries_kept_raw(tmp_path):
    script = tmp_path / "x.iss"
    script.write_text(
        "[Setup]\nAppName=X\nAppVersion=1.0\n"
        '[Files]\nSource: "a.exe"; DestDir: "{app}"; FutureParam: 42\n',
        encoding="utf-8",
    )
    installer = import_iss(script)
    assert len(installer.files) == 0
    assert len(installer.files.raw) == 1
    assert "FutureParam: 42" in installer.to_iss()


def test_missing_setup_raises():
    import tempfile

    with tempfile.NamedTemporaryFile("w", suffix=".iss", delete=False) as f:
        f.write("[Files]\n")
        path = f.name
    try:
        with pytest.raises(IssValidationError):
            import_iss(path)
    finally:
        Path(path).unlink()
