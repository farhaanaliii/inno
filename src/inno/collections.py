from __future__ import annotations

from collections.abc import Callable
from typing import Generic, TypeVar

from inno.errors import IssValidationError
from inno.sections import (
    Component,
    DeleteEntry,
    Dir,
    File,
    Icon,
    IniEntry,
    Language,
    Message,
    RegistryValue,
    RunEntry,
    Task,
    Type,
)

T = TypeVar("T")


class Collection(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []
        self.raw: list[str] = []

    def add(self, item: T) -> T:
        self._items.append(item)
        return item

    def remove(self, predicate: Callable[[T], bool]) -> int:
        before = len(self._items)
        self._items = [i for i in self._items if not predicate(i)]
        return before - len(self._items)

    def find(self, predicate: Callable[[T], bool]) -> list[T]:
        return [i for i in self._items if predicate(i)]

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items)


class Languages(Collection[Language]):
    pass


class Messages(Collection[Message]):
    pass


class Types(Collection[Type]):
    pass


class Components(Collection[Component]):
    pass


class Tasks(Collection[Task]):
    def add(self, item: Task) -> Task:
        if any(t.name == item.name for t in self._items):
            raise IssValidationError(f"Duplicate task name: {item.name!r}")
        return super().add(item)


class Dirs(Collection[Dir]):
    pass


class Files(Collection[File]):
    pass


class Icons(Collection[Icon]):
    pass


class IniEntries(Collection[IniEntry]):
    pass


class Registry(Collection[RegistryValue]):
    pass


class RunEntries(Collection[RunEntry]):
    pass


class DeleteEntries(Collection[DeleteEntry]):
    pass
