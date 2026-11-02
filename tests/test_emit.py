from inno import defines as ispp
from inno.app import App
from inno.code import previous_version_check
from inno.defines import Defines
from inno.document import Installer
from inno.enums import Compression, WizardStyle
from inno.sections import File, Icon, Language, RunEntry, Task
from inno.setup import Setup


def build_vidownloader() -> Installer:
    d = Defines()
    d.from_app(
        name="ViDownloader",
        version="2.28.0",
        publisher="FTools",
        url="https://ftoolz.org",
        exe_name="ViDownloader.exe",
    )
    installer = Installer(
        app=App(
            name="ViDownloader",
            version="2.28.0",
            publisher="FTools",
            app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
            website="https://ftoolz.org",
        ),
        setup=Setup(
            app_name=ispp.inline("MyAppName"),
            app_version=ispp.inline("MyAppVersion"),
            app_id="{{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
            default_dir_name=ispp.inline("MyAppPublisher", prefix="{autopf}\\")
            + "\\"
            + ispp.inline("MyAppName"),
            disable_dir_page=True,
            disable_program_group_page=True,
            output_dir="build",
            output_base_filename="ViDownloader-v2.28.0-Setup",
            setup_icon_file=r"resources\icon.ico",
            compression=Compression.LZMA2_MAX,
            solid_compression=True,
            wizard_style=WizardStyle.MODERN,
            uninstall_display_icon=r"{app}\{#MyAppExeName}",
            architectures_install_in_64bit_mode="x64compatible",
        ),
        defines=d,
        header_comment="Inno Setup Script for ViDownloader",
    )
    installer.languages.add(Language(name="english", messages_file="compiler:Default.isl"))
    installer.tasks.add(
        Task(
            name="desktopicon",
            description="{cm:CreateDesktopIcon}",
            group_description="{cm:AdditionalIcons}",
            flags=["unchecked"],
        )
    )
    installer.files.add(
        File(source=r"build\main.dist\ViDownloader.exe", dest_dir="{app}", flags=["ignoreversion"])
    )
    installer.icons.add(
        Icon(
            name=r"{autodesktop}\{#MyAppName}",
            filename=r"{app}\{#MyAppExeName}",
            tasks="desktopicon",
        )
    )
    installer.run.add(
        RunEntry(
            filename=r"{app}\{#MyAppExeName}",
            description="{cm:LaunchProgram,ViDownloader}",
            flags=["nowait", "postinstall"],
        )
    )
    installer.code.add_unit(
        previous_version_check(
            app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}", prompt="Uninstall old?"
        )
    )
    return installer


def test_vidownloader_golden():
    iss = build_vidownloader().to_iss()
    lines = iss.split("\r\n")
    assert lines[0] == "; Inno Setup Script for ViDownloader"
    assert '#define MyAppName "ViDownloader"' in lines
    assert "[Setup]" in lines
    assert "AppName={#MyAppName}" in lines
    assert "AppVersion={#MyAppVersion}" in lines
    assert "AppId={{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}" in lines
    assert r"DefaultDirName={autopf}\{#MyAppPublisher}\{#MyAppName}" in lines
    assert "DisableDirPage=yes" in lines
    assert "Compression=lzma2/max" in lines
    assert "SolidCompression=yes" in lines
    assert "WizardStyle=modern" in lines
    assert r"UninstallDisplayIcon={app}\{#MyAppExeName}" in lines
    assert "[Languages]" in lines
    assert "Name: english; MessagesFile: compiler:Default.isl" in lines
    assert "[Tasks]" in lines
    assert (
        "Name: desktopicon; Description: {cm:CreateDesktopIcon}; "
        "GroupDescription: {cm:AdditionalIcons}; Flags: unchecked"
    ) in lines
    assert "[Files]" in lines
    assert (
        r"Source: build\main.dist\ViDownloader.exe; DestDir: {app}; Flags: ignoreversion" in lines
    )
    assert "[Icons]" in lines
    assert (
        r"Name: {autodesktop}\{#MyAppName}; Filename: {app}\{#MyAppExeName}; "
        "Tasks: desktopicon"
    ) in lines
    assert "[Run]" in lines
    assert (
        "Filename: {app}\\{#MyAppExeName}; Description: {cm:LaunchProgram,ViDownloader}; "
        "Flags: nowait postinstall"
    ) in lines
    assert "[Code]" in lines
    assert "function InitializeSetup(): Boolean;" in lines
    assert iss.endswith("\r\n")
    assert "\n\n" not in iss.replace("\r\n", "\n").replace("\n\n", "\x00")


def test_emit_is_deterministic():
    assert build_vidownloader().to_iss() == build_vidownloader().to_iss()


def test_empty_sections_are_omitted():
    installer = Installer(
        app=App(name="X", version="1.0"), setup=Setup(app_name="X", app_version="1.0")
    )
    installer.files.add(File(source="a.exe", dest_dir="{app}"))
    iss = installer.to_iss()
    assert "[Tasks]" not in iss
    assert "[Registry]" not in iss
    assert "[Code]" not in iss
    assert "[Files]" in iss


def test_raw_setup_lines_land_in_setup_section():
    installer = Installer(
        app=App(name="X", version="1.0"), setup=Setup(app_name="X", app_version="1.0")
    )
    installer.files.add(File(source="a.exe", dest_dir="{app}"))
    installer.raw_setup_lines.append(";PrivilegesRequired=lowest")
    iss = installer.to_iss()
    setup_block = iss.split("[Setup]")[1].split("\r\n\r\n")[0]
    assert ";PrivilegesRequired=lowest" in setup_block


def test_values_with_spaces_are_quoted():
    installer = Installer(
        app=App(name="X", version="1.0"), setup=Setup(app_name="My App", app_version="1.0")
    )
    installer.files.add(File(source="a.exe", dest_dir="{app}"))
    iss = installer.to_iss()
    assert 'AppName="My App"' in iss


def test_section_order():
    installer = build_vidownloader()
    iss = installer.to_iss()
    order = ["[Setup]", "[Languages]", "[Tasks]", "[Files]", "[Icons]", "[Run]", "[Code]"]
    positions = [iss.index(s) for s in order]
    assert positions == sorted(positions)
