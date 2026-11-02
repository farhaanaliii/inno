from __future__ import annotations

import re
from dataclasses import dataclass, field

from inno.errors import IssValidationError

EVENT_FUNCTIONS = {
    "InitializeSetup": "function InitializeSetup(): Boolean;",
    "InitializeWizard": "procedure InitializeWizard();",
    "DeinitializeSetup": "procedure DeinitializeSetup();",
    "CurStepChanged": "procedure CurStepChanged(CurStep: TSetupStep);",
    "CurInstallProgressChanged": "procedure CurInstallProgressChanged(CurProgress, MaxProgress: Integer);",
    "NextButtonClick": "function NextButtonClick(CurPageID: Integer): Boolean;",
    "BackButtonClick": "function BackButtonClick(CurPageID: Integer): Boolean;",
    "CancelButtonClick": "procedure CancelButtonClick(CurPageID: Integer; var Cancel, Confirm: Boolean);",
    "ShouldSkipPage": "function ShouldSkipPage(PageID: Integer): Boolean;",
    "CheckPassword": "function CheckPassword(Password: String): Boolean;",
    "NeedRestart": "function NeedRestart(): Boolean;",
    "PrepareToInstall": "function PrepareToInstall(var NeedsRestart: Boolean): String;",
    "UpdateReadyMemo": "function UpdateReadyMemo(Space, NewLine, MemoUserInfoInfo, "
    "MemoDirInfo, MemoTypeInfo, MemoComponentsInfo, MemoGroupInfo, "
    "MemoTasksInfo: String): String;",
    "RegisterPreviousData": "procedure RegisterPreviousData(PreviousDataKey: Integer);",
    "CheckSerial": "function CheckSerial(Serial: String): Boolean;",
    "InitializeUninstall": "function InitializeUninstall(): Boolean;",
    "DeinitializeUninstall": "procedure DeinitializeUninstall();",
    "CurUninstallStepChanged": "procedure CurUninstallStepChanged(CurUninstallStep: "
    "TUninstallStep);",
    "UninstallNeedRestart": "function UninstallNeedRestart(): Boolean;",
}

_ROUTINE_RE = re.compile(r"^(?:function|procedure)\s+(\w+)", re.IGNORECASE | re.MULTILINE)


def _defined_routines(pascal: str) -> set[str]:
    return set(_ROUTINE_RE.findall(pascal))


def _pascal_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


@dataclass(kw_only=True)
class CodeUnit:
    name: str
    blocks: list[str] = field(default_factory=list)

    def add_pascal(self, pascal: str) -> str:
        block = pascal.strip("\n")
        if not block.strip():
            raise IssValidationError("Pascal block must not be empty")
        self.blocks.append(block)
        return block

    add_function = add_pascal

    def defined_routines(self) -> set[str]:
        routines: set[str] = set()
        for block in self.blocks:
            routines |= _defined_routines(block)
        return routines


@dataclass(kw_only=True)
class Code:
    units: list[CodeUnit] = field(default_factory=list)
    raw_blocks: list[str] = field(default_factory=list)

    def add_pascal(self, pascal: str) -> str:
        block = pascal.strip("\n")
        if not block.strip():
            raise IssValidationError("Pascal block must not be empty")
        self._check_duplicates(_defined_routines(block))
        self.raw_blocks.append(block)
        return block

    def add_unit(self, unit: CodeUnit) -> CodeUnit:
        self._check_duplicates(unit.defined_routines())
        self.units.append(unit)
        return unit

    def _check_duplicates(self, routines: set[str]) -> None:
        existing: set[str] = set()
        for unit in self.units:
            existing |= unit.defined_routines()
        for block in self.raw_blocks:
            existing |= _defined_routines(block)
        clashes = sorted(routines & existing)
        if clashes:
            raise IssValidationError(f"Duplicate Pascal routine(s): {', '.join(clashes)}")

    def emit(self) -> str:
        parts: list[str] = []
        for unit in self.units:
            parts.extend(unit.blocks)
        parts.extend(self.raw_blocks)
        return "\n\n".join(parts)


def previous_version_check(
    *, app_id: str, prompt: str | None = None, uninstall_params: str = "/SILENT"
) -> CodeUnit:
    if not app_id.strip():
        raise IssValidationError("previous_version_check requires app_id")
    prompt = (
        prompt
        if prompt is not None
        else ("A previous version is installed. Do you want to uninstall it first?")
    )
    key = "'Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\" + app_id + "_is1'"
    unit = CodeUnit(name="PreviousVersionCheck")
    unit.add_pascal(
        "function InitializeSetup(): Boolean;\n"
        "var\n"
        "  ResultCode: Integer;\n"
        "  UninstallPath: String;\n"
        "begin\n"
        f"  if RegQueryStringValue(HKLM, {key}, 'UninstallString', UninstallPath) then\n"
        "  begin\n"
        f"    if MsgBox({_pascal_str(prompt)}, mbConfirmation, MB_YESNO) = IDYES then\n"
        "    begin\n"
        f"      Exec(RemoveQuotes(UninstallPath), {_pascal_str(uninstall_params)}, '', "
        "SW_HIDE, ewWaitUntilTerminated, ResultCode);\n"
        "    end;\n"
        "  end;\n"
        "  Result := True;\n"
        "end;"
    )
    return unit
