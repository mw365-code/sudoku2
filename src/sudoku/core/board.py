from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Set, Tuple

from .rules import find_conflicts, is_valid_move, peers
from .types import GridValue, IllegalMoveError, InvalidPuzzleError, Move

Coord = Tuple[int, int]


def _empty_notes() -> List[List[Set[int]]]:
    return [[set() for _ in range(9)] for _ in range(9)]


@dataclass(slots=True)
class Board:
    """
    Sudoku board state.

    - grid[r][c] is 0..9 (0 = empty)
    - fixed[r][c] True means it's a given/clue that cannot be changed
    - notes[r][c] is a set of candidate notes (1..9) for UI convenience
    """
    grid: List[List[GridValue]]
    fixed: List[List[bool]]
    notes: List[List[Set[int]]]

    @staticmethod
    def empty() -> "Board":
        return Board(
            grid=[[0] * 9 for _ in range(9)],
            fixed=[[False] * 9 for _ in range(9)],
            notes=_empty_notes(),
        )

    @staticmethod
    def from_string(puzzle: str) -> "Board":
        """
        Parse an 81-char puzzle string:
        - digits 1..9 are givens
        - '.' or '0' are empty
        Whitespace is ignored.
        """
        chars = [ch for ch in puzzle if not ch.isspace()]
        if len(chars) != 81:
            raise InvalidPuzzleError("Puzzle must have exactly 81 non-whitespace characters.")

        b = Board.empty()
        for i, ch in enumerate(chars):
            r, c = divmod(i, 9)
            if ch in (".", "0"):
                continue
            if ch.isdigit() and "1" <= ch <= "9":
                v = int(ch)
                b.grid[r][c] = v
                b.fixed[r][c] = True
            else:
                raise InvalidPuzzleError(f"Invalid character '{ch}' at index {i}.")

        # Validate givens
        conflicts = find_conflicts(b.grid)
        if conflicts:
            raise InvalidPuzzleError(f"Puzzle has conflicts in givens: {sorted(conflicts)}")

        return b

    def clone(self) -> "Board":
        return Board(
            grid=[row[:] for row in self.grid],
            fixed=[row[:] for row in self.fixed],
            notes=[[set(s) for s in row] for row in self.notes],
        )

    def value_at(self, row: int, col: int) -> GridValue:
        return self.grid[row][col]

    def is_fixed(self, row: int, col: int) -> bool:
        return self.fixed[row][col]

    def conflicts(self) -> Set[Coord]:
        return find_conflicts(self.grid)

    def is_valid_placement(self, row: int, col: int, value: int) -> bool:
        return is_valid_move(self.grid, row, col, value)

    def apply_move(self, move: Move) -> None:
        """Apply a move with rule checks."""
        r, c, v = move.row, move.col, move.value
        if self.fixed[r][c]:
            raise IllegalMoveError("Cannot change a fixed (given) cell.")
        if v != 0 and not self.is_valid_placement(r, c, v):
            raise IllegalMoveError("Move conflicts with existing values.")
        self.grid[r][c] = v
        # clearing notes when placing a value is convenient
        self.notes[r][c].clear()

    def set_value(self, row: int, col: int, value: int) -> None:
        self.apply_move(Move(row, col, value))

    def clear_cell(self, row: int, col: int) -> None:
        self.set_value(row, col, 0)

    def toggle_note(self, row: int, col: int, value: int) -> None:
        if self.fixed[row][col]:
            raise IllegalMoveError("Cannot add notes to a fixed cell.")
        if not (1 <= value <= 9):
            raise ValueError("Note value must be in 1..9")
        if self.grid[row][col] != 0:
            # notes are meaningless on filled cells; ignore or clear
            self.notes[row][col].clear()
            return
        s = self.notes[row][col]
        if value in s:
            s.remove(value)
        else:
            s.add(value)

    def candidates(self, row: int, col: int) -> Set[int]:
        """Legal values for an empty cell based on current grid."""
        if self.grid[row][col] != 0:
            return set()
        used = set()
        for pr, pc in peers(row, col):
            v = self.grid[pr][pc]
            if v != 0:
                used.add(v)
        return {v for v in range(1, 10) if v not in used}

    def to_string(self) -> str:
        """81-char string with '.' for empties."""
        out = []
        for r in range(9):
            for c in range(9):
                v = self.grid[r][c]
                out.append(str(v) if v != 0 else ".")
        return "".join(out)

    def pretty(self) -> str:
        """Human-friendly multiline text."""
        lines: List[str] = []
        for r in range(9):
            if r in (3, 6):
                lines.append("------+-------+------")
            row_parts = []
            for c in range(9):
                if c in (3, 6):
                    row_parts.append("|")
                v = self.grid[r][c]
                row_parts.append(str(v) if v != 0 else ".")
            lines.append(" ".join(row_parts))
        return "\n".join(lines)