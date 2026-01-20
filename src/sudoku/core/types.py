from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


GridValue = int  # 0 means empty, 1..9 are filled values


class SudokuError(Exception):
    """Base error for Sudoku domain problems."""


class InvalidPuzzleError(SudokuError):
    """Puzzle is malformed or violates Sudoku rules."""


class IllegalMoveError(SudokuError):
    """A move violates Sudoku rules or tries to change a fixed cell."""


@dataclass(frozen=True, slots=True)
class Move:
    row: int
    col: int
    value: GridValue  # 0..9

    def __post_init__(self) -> None:
        if not (0 <= self.row < 9 and 0 <= self.col < 9):
            raise ValueError("row/col must be in 0..8")
        if not (0 <= self.value <= 9):
            raise ValueError("value must be in 0..9")


@dataclass(frozen=True, slots=True)
class Hint:
    row: int
    col: int
    value: int
    reason: str = "Derived from solver"

    def __post_init__(self) -> None:
        if not (0 <= self.row < 9 and 0 <= self.col < 9):
            raise ValueError("row/col must be in 0..8")
        if not (1 <= self.value <= 9):
            raise ValueError("hint value must be in 1..9")