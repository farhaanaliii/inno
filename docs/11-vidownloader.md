# Worked Example: ViDownloader (validated against the real script)

The real `installer.iss.template` for ViDownloader, mapped line-for-line to
the implemented API. Every construct below appears in the actual script.

```python
from inno import (
    App, Compression, Define, File, Icon, Installer, Language, RunEntry,
    Setup, Task, WizardStyle, ispp, previous_version_check,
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
        # Literal braces are written doubled, exactly as Inno expects —
        # the emitter passes strings through verbatim.
        app_id="{{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
        default_dir_name=ispp.inline("MyAppPublisher", prefix="{autopf}\\")
            + "\\" + ispp.inline("MyAppName"),
        disable_dir_page=True,
        disable_program_group_page=True,
        source_dir="..",
        license_file="LICENSE",
        output_dir="build",
        output_base_filename="ViDownloader-v2.28.0-Setup",
        setup_icon_file=r"resources\icon.ico",
        compression=Compression.LZMA2_MAX,
        solid_compression=True,
        wizard_style=WizardStyle.MODERN,
        uninstall_display_icon=r"{app}\{#MyAppExeName}",
        architectures_install_in_64bit_mode="x64compatible",
    ),
)

installer.defines.add(Define(name="MyAppName", value="ViDownloader"))
installer.defines.add(Define(name="MyAppVersion", value="2.28.0"))
installer.defines.add(Define(name="MyAppPublisher", value="FTools"))
installer.defines.add(Define(name="MyAppURL", value="https://ftoolz.org"))
installer.defines.add(Define(name="MyAppExeName", value="ViDownloader.exe"))
# ISPP expression defines — emitted raw, not quoted:
installer.defines.add(Define(name="MyAppAssocName",
                             value=ispp.expr('MyAppName + " File"')))
installer.defines.add(Define(name="MyAppAssocExt", value=".vdl"))
installer.defines.add(Define(name="MyAppAssocKey",
    value=ispp.expr('StringChange(MyAppAssocName, " ", "") + MyAppAssocExt')))

installer.languages.add(Language(name="english", messages_file="compiler:Default.isl"))

installer.tasks.add(Task(
    name="desktopicon",
    description="{cm:CreateDesktopIcon}",
    group_description="{cm:AdditionalIcons}",
    flags=["unchecked"],
))
installer.tasks.add(Task(
    name="defenderexclusion",
    description="Add installation folder to Windows Defender exclusions "
                "(recommended to prevent false positives)",
    group_description="Security:",
    flags=["unchecked"],
))

installer.files.add(File(
    source="build\\main.dist\\ViDownloader.exe",
    dest_dir="{app}",
    flags=["ignoreversion"],
))
installer.files.add(File(
    source="build\\main.dist\\*",
    dest_dir="{app}",
    flags=["ignoreversion", "recursesubdirs", "createallsubdirs"],
))

installer.icons.add(Icon(
    name=r"{autoprograms}\{#MyAppName}",
    filename=r"{app}\{#MyAppExeName}",
))
installer.icons.add(Icon(
    name=r"{autodesktop}\{#MyAppName}",
    filename=r"{app}\{#MyAppExeName}",
    tasks="desktopicon",
))

# Commented-out directives ride along as raw setup lines:
installer.raw_setup_lines.append(
    "; Uncomment the following line to run in non administrative install mode "
    "(install for current user only.)")
installer.raw_setup_lines.append(";PrivilegesRequired=lowest")

installer.run.add(RunEntry(
    filename="powershell.exe",
    parameters="-ExecutionPolicy Bypass -NoProfile -Command "
               "\"Add-MpPreference -ExclusionPath '{app}' "
               "-ErrorAction SilentlyContinue\"",
    status_msg="Adding Windows Defender exclusion...",
    flags=["runhidden"],
    tasks="defenderexclusion",
    comment="Add Windows Defender exclusion if user selected the option",
))
installer.run.add(RunEntry(
    filename=r"{app}\{#MyAppExeName}",
    # Nested {#...} inside {cm:...} — the emitter keeps the string opaque.
    description=r"{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}",
    flags=["nowait", "postinstall"],
    comment="Launch application after installation",
))

installer.code.add_unit(previous_version_check(
    app_id="{8F7A9C3D-5E4B-4A2C-9F1D-3B8E6C4A7D9F}",
    prompt="A previous version of {#MyAppName} is installed. "
           "Do you want to uninstall it first?",
    uninstall_params="/SILENT",
))

installer.generate("installer.iss")
result = installer.build("build/")
assert result.success
```

## What the real script proved the design needs

- **Expression defines.** `#define MyAppAssocName MyAppName + " File"` is not a
  string literal — `Define` takes either a Python value (emitted quoted) or
  `ispp.expr(...)` (emitted raw). Without this, the assoc block is
  unrepresentable.
- **Literal braces are the user's syntax.** `AppId={{8F7A...}` — you write Inno
  syntax exactly as Inno expects it; the emitter never touches braces, so
  `{#...}`, `{app}`, and `{cm:...}` pass through byte-identical.
- **Opaque strings.** `{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}`
  must pass through byte-identical; the emitter does no brace processing inside
  plain strings.
- **Commented-out directives.** `;PrivilegesRequired=lowest` rides as a raw
  setup line — the model doesn't need a "disabled directive" concept.
- **Prompting uninstaller.** The real `InitializeSetup` asks via `MsgBox`
  (MB_YESNO/IDYES) and runs the old uninstaller with `/SILENT`,
  `ewWaitUntilTerminated`. The `previous_version_check` generator takes
  `app_id=`, `prompt=`, and `uninstall_params=` for exactly this shape.
- **Unused defines are fine.** The assoc defines aren't referenced elsewhere in
  the script; the model keeps what it's given without pruning.
