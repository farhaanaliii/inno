import pytest

from inno.collections import Files, Tasks
from inno.errors import IssValidationError
from inno.sections import File, Task


def test_add_returns_item_and_len():
    files = Files()
    f = files.add(File(source="a.exe", dest_dir="{app}"))
    assert len(files) == 1
    assert next(iter(files)) is f


def test_remove_by_predicate():
    files = Files()
    files.add(File(source="a.exe", dest_dir="{app}"))
    files.add(File(source="b.exe", dest_dir="{app}"))
    removed = files.remove(lambda f: f.source.name == "a.exe")
    assert removed == 1
    assert len(files) == 1


def test_find():
    files = Files()
    files.add(File(source="a.exe", dest_dir="{app}"))
    files.add(File(source="b.exe", dest_dir="{tmp}"))
    found = files.find(lambda f: f.dest_dir == "{app}")
    assert len(found) == 1


def test_duplicate_task_name_rejected():
    tasks = Tasks()
    tasks.add(Task(name="desktopicon", description="d"))
    with pytest.raises(IssValidationError):
        tasks.add(Task(name="desktopicon", description="d2"))


def test_clear():
    tasks = Tasks()
    tasks.add(Task(name="a", description="d"))
    tasks.clear()
    assert len(tasks) == 0
