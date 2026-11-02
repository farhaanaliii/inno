import pytest

from inno.app import App
from inno.enums import Compression, Privileges, WizardStyle
from inno.errors import IssValidationError
from inno.setup import Setup


def test_app_requires_name_and_version():
    with pytest.raises(IssValidationError):
        App(name=" ", version="1.0")
    with pytest.raises(IssValidationError):
        App(name="X", version="")
    a = App(name="ViDownloader", version="2.28.0", publisher="FTools")
    assert a.publisher == "FTools"


def test_setup_requires_identity():
    with pytest.raises(IssValidationError):
        Setup(app_name="", app_version="1.0")
    with pytest.raises(IssValidationError):
        Setup(app_name="X", app_version="  ")


def test_setup_optional_fields_default_none():
    s = Setup(app_name="X", app_version="1.0")
    assert s.compression is None
    assert s.wizard_style is None
    assert s.disable_dir_page is None


def test_setup_accepts_enums():
    s = Setup(
        app_name="X",
        app_version="1.0",
        compression=Compression.LZMA2_MAX,
        wizard_style=WizardStyle.MODERN,
        privileges_required=Privileges.ADMIN,
        solid_compression=True,
        disable_dir_page=True,
    )
    assert s.compression is Compression.LZMA2_MAX
    assert s.solid_compression is True
