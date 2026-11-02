# Worked Example: ViDownloader

End-to-end sketch of the reference installer in the proposed API. Reconstructed
from the feature description (metadata, setup config, languages, tasks,
recursive files, shortcuts, conditional PowerShell execution, post-install
launch, and an `InitializeSetup` that detects a previous version via the
registry and uninstalls it first). The actual `.iss` was not available while
writing this — it should be validated line-for-line against the real script
before implementation (see `12-open-questions.md`).

```python
from pathlib import Path
from inno import (
    Installer, App, Setup, Language, Task, File, Icon, RunEntry,
    RegistryValue, RegistryRoot, RegistryValueType, previous_version_check,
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
        default_dir_name=r"{autopf}\FTools\ViDownloader",
        default_group_name="FTools\\ViDownloader",
        output_dir="dist",
        output_base_filename="ViDownloader-Setup-2.28.0",
        compression="lzma2/max",
        solid_compression=True,
        wizard_style="modern",
        privileges_required="admin",
        uninstall_display_icon="{app}\\ViDownloader.exe",
    ),
)

installer.defines.from_app()  # #define MyAppName "ViDownloader" etc.

installer.languages.add(Language("english", r"compiler:Default.isl"))

installer.tasks.add(Task(
    name="desktopicon",
    description="{cm:CreateDesktopIcon}",
    group_description="{cm:AdditionalIcons}",
    flags=["unchecked"],
))

installer.files.add(File(
    source=Path("build/main.dist") / "**",
    dest_dir="{app}",
    flags=["recursesubdirs", "createallsubdirs", "ignoreversion"],
))

installer.icons.add(Icon(
    name="{group}\\ViDownloader",
    filename="{app}\\ViDownloader.exe",
))
installer.icons.add(Icon(
    name="{autodesktop}\\ViDownloader",
    filename="{app}\\ViDownloader.exe",
    tasks="desktopicon",
))

installer.registry.add(RegistryValue(
    root=RegistryRoot.HKLM,
    subkey=r"SOFTWARE\FTools\ViDownloader",
    value_type=RegistryValueType.STRING,
    value_name="InstallDir",
    value_data="{app}",
    flags=["uninsdeletekey"],
))

installer.run.add(RunEntry(
    filename="powershell.exe",
    parameters="-ExecutionPolicy Bypass -File \"{app}\\scripts\\postinstall.ps1\"",
    flags=["runhidden", "waituntilterminated"],
    check="IsAdmin",
))
installer.run.add(RunEntry(
    filename="{app}\\ViDownloader.exe",
    description="{cm:LaunchProgram,ViDownloader}",
    flags=["postinstall", "nowait", "skipifsilent"],
))

installer.code.add_unit(previous_version_check(
    app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
    uninstall_key=r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}_is1",
))

installer.generate("installer.iss")
result = installer.build("dist/")
assert result.success, [d.message for d in result.diagnostics]
```

What this exercises: `App`-driven defines, `[Setup]` breadth, `[Languages]`,
`[Tasks]` with flags, recursive `[Files]`, `[Icons]` bound to tasks,
`[Registry]` with uninstall cleanup, `[Run]` with `Check` expressions and
PowerShell invocation, and generated `[Code]` coexisting with Python-defined
configuration — the exact shape the reference script demands.
