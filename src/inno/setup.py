from __future__ import annotations

from dataclasses import dataclass

from inno.enums import Compression, Privileges, SetupArchitecture, WizardStyle
from inno.errors import IssValidationError


@dataclass(kw_only=True)
class Setup:
    app_name: str
    app_version: str
    app_ver_name: str | None = None
    app_id: str | None = None
    app_publisher: str | None = None
    app_copyright: str | None = None
    app_publisher_url: str | None = None
    app_support_url: str | None = None
    app_updates_url: str | None = None
    app_modify_path: str | None = None
    version_info_version: str | None = None
    version_info_description: str | None = None
    output_dir: str | None = None
    output_base_filename: str | None = None
    output: bool | None = None
    output_manifest_file: str | None = None
    default_dir_name: str | None = None
    default_group_name: str | None = None
    source_dir: str | None = None
    privileges_required: Privileges | None = None
    privileges_required_overrides_allowed: str | None = None
    disable_dir_page: bool | None = None
    disable_program_group_page: bool | None = None
    disable_ready_page: bool | None = None
    disable_welcome_page: bool | None = None
    architectures_allowed: str | None = None
    architectures_install_in_64bit_mode: str | None = None
    setup_architecture: SetupArchitecture | None = None
    min_version: str | None = None
    only_below_version: str | None = None
    changes_associations: bool | None = None
    use_previous_app_dir: str | None = None
    use_previous_group: str | None = None
    use_previous_setup_type: str | None = None
    use_previous_tasks: str | None = None
    use_previous_user_info: str | None = None
    dir_exists_warning: bool | None = None
    compression: Compression | None = None
    solid_compression: bool | None = None
    compression_threads: int | None = None
    internal_compress_level: str | None = None
    lzma_dictionary_size: int | None = None
    lzma_block_size: int | None = None
    lzma_match_finder: str | None = None
    lzma_num_fast_bytes: int | None = None
    lzma_algorithm: int | None = None
    lzma_use_separate_process: bool | None = None
    encryption: str | None = None
    disk_spanning: bool | None = None
    disk_slice_size: int | None = None
    slices_per_disk: int | None = None
    reserve_bytes: int | None = None
    merge_duplicate_files: bool | None = None
    sign_tool: str | None = None
    signed_uninstaller: bool | None = None
    signed_uninstaller_dir: str | None = None
    sign_tool_retry_count: int | None = None
    setup_icon_file: str | None = None
    wizard_style: WizardStyle | None = None
    wizard_image_file: str | None = None
    wizard_small_image_file: str | None = None
    wizard_image_back_color: str | None = None
    license_file: str | None = None
    info_before_file: str | None = None
    info_after_file: str | None = None
    show_language_dialog: bool | None = None
    uninstall_display_icon: str | None = None
    uninstall_display_name: str | None = None
    terminal_services_aware: bool | None = None
    restart_applications: bool | None = None
    close_applications: bool | None = None
    time_stamps_in_utc: bool | None = None
    use_setup_ldr: bool | None = None
    comment: str | None = None

    def __post_init__(self) -> None:
        if not self.app_name.strip():
            raise IssValidationError("Setup requires app_name")
        if not self.app_version.strip():
            raise IssValidationError("Setup requires app_version")
