from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .board import Board
from .types import Move


class Command(Protocol):
    def apply(self, board: Board) -> None:
        ...

    def undo(self, board: Board) -> None:
        ...


@dataclass(slots=True)
class PlaceValueCommand:
    """
    Place a value into a cell and allow undo.
    """
    row: int
    col: int
    value: int
    _previous: int | None = None

    def apply(self, board: Board) -> None:
        self._previous = board.value_at(self.row, self.col)
        board.set_value(self.row, self.col, self.value)

    def undo(self, board: Board) -> None:
        if self._previous is None:
            return
        board.set_value(self.row, self.col, self._previous)


@dataclass(slots=True)
class ClearCellCommand:
    row: int
    col: int
    _previous: int | None = None

    def apply(self, board: Board) -> None:
        self._previous = board.value_at(self.row, self.col)
        board.clear_cell(self.row, self.col)

    def undo(self, board: Board) -> None:
        if self._previous is None:
            return
        board.set_value(self.row, self.col, self._previous)