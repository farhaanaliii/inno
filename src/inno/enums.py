from enum import Enum


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class Compression(Enum):
    NONE = "none"
    ZIP = "zip"
    ZIP_1 = "zip/1"
    ZIP_2 = "zip/2"
    ZIP_3 = "zip/3"
    ZIP_4 = "zip/4"
    ZIP_5 = "zip/5"
    ZIP_6 = "zip/6"
    ZIP_7 = "zip/7"
    ZIP_8 = "zip/8"
    ZIP_9 = "zip/9"
    BZIP = "bzip"
    BZIP_1 = "bzip/1"
    BZIP_2 = "bzip/2"
    BZIP_3 = "bzip/3"
    BZIP_4 = "bzip/4"
    BZIP_5 = "bzip/5"
    BZIP_6 = "bzip/6"
    BZIP_7 = "bzip/7"
    BZIP_8 = "bzip/8"
    BZIP_9 = "bzip/9"
    LZMA = "lzma"
    LZMA_FAST = "lzma/fast"
    LZMA_NORMAL = "lzma/normal"
    LZMA_MAX = "lzma/max"
    LZMA_ULTRA = "lzma/ultra"
    LZMA2 = "lzma2"
    LZMA2_FAST = "lzma2/fast"
    LZMA2_NORMAL = "lzma2/normal"
    LZMA2_MAX = "lzma2/max"
    LZMA2_ULTRA = "lzma2/ultra"
    LZMA2_ULTRA64 = "lzma2/ultra64"


class Privileges(Enum):
    ADMIN = "admin"
    LOWEST = "lowest"


class WizardStyle(Enum):
    CLASSIC = "classic"
    MODERN = "modern"


class SetupArchitecture(Enum):
    X86 = "x86"
    X64 = "x64"


class RegistryRoot(Enum):
    HKCR = "HKCR"
    HKCU = "HKCU"
    HKLM = "HKLM"
    HKU = "HKU"
    HKCC = "HKCC"
    HKCR64 = "HKCR64"
    HKCU64 = "HKCU64"
    HKLM64 = "HKLM64"
    HKU64 = "HKU64"
    HKCC64 = "HKCC64"


class RegistryValueType(Enum):
    NONE = "none"
    STRING = "string"
    EXPANDSZ = "expandsz"
    MULTISZ = "multisz"
    DWORD = "dword"
    BINARY = "binary"
    QWORD = "qword"


class DeleteType(Enum):
    FILES = "files"
    FILESANDORDIRS = "filesandordirs"
    DIRIFEMPTY = "dirifempty"
