from pathlib import Path

from inno import App, File, Icon, Installer, Setup, SetupArchitecture, Task

installer = Installer(
    app=App(name="MyApp", version="1.0.0", publisher="Example Publisher"),
    setup=Setup(
        app_name="MyApp",
        app_version="1.0.0",
        app_publisher="Example Publisher",
        default_dir_name=r"{autopf}\MyApp",
        default_group_name="MyApp",
        output_base_filename="MyApp-1.0.0-setup",
        setup_architecture=SetupArchitecture.X64,
        architectures_allowed="x64compatible",
        architectures_install_in_64bit_mode="x64compatible",
    ),
)

installer.files.add(File(source=r"build\MyApp.exe", dest_dir="{app}"))
installer.icons.add(Icon(name=r"{group}\MyApp", filename=r"{app}\MyApp.exe"))
installer.tasks.add(
    Task(
        name="desktopicon",
        description="Create a desktop shortcut",
        group_description="Additional shortcuts:",
    )
)
installer.icons.add(
    Icon(
        name=r"{autodesktop}\MyApp",
        filename=r"{app}\MyApp.exe",
        tasks="desktopicon",
    )
)

if __name__ == "__main__":
    output = Path(__file__).with_name("basic_installer.iss")
    installer.generate(output)
    print(output)
