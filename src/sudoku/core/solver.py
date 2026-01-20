from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from .board import Board
from .rules import is_solved
from .types import Hint, InvalidPuzzleError


def _find_best_empty_cell(b: Board) -> Optional[Tuple[int, int, set[int]]]:
    """
    Pick the empty cell with the fewest candidates (MRV heuristic).
    Returns (row, col, candidates) or None if no empties.
    """
    best = None
    best_cands: set[int] | None = None
    for r in range(9):
        for c in range(9):
            if b.grid[r][c] != 0:
                continue
            cands = b.candidates(r, c)
            if best is None or len(cands) < len(best_cands or set(range(1, 10))):
                best = (r, c)
                best_cands = cands
                if len(cands) <= 1:
                    return r, c, cands
    if best is None:
        return None
    r, c = best
    return r, c, best_cands or set()


def solve(board: Board) -> Optional[Board]:
    """
    Solve Sudoku using backtracking + MRV.
    Returns a NEW solved Board, or None if no solution exists.
    """
    b = board.clone()

    # quick reject if initial state has conflicts
    if b.conflicts():
        raise InvalidPuzzleError("Board has conflicts; cannot solve.")

    def backtrack() -> bool:
        pick = _find_best_empty_cell(b)
        if pick is None:
            return is_solved(b.grid)

        r, c, cands = pick
        if len(cands) == 0:
            return False

        for v in sorted(cands):
            b.grid[r][c] = v
            if not b.conflicts():  # small pruning; conflicts() is fine for Sudoku size
                if backtrack():
                    return True
            b.grid[r][c] = 0
        return False

    if backtrack():
        return b
    return None


def next_hint(board: Board) -> Optional[Hint]:
    """
    Very simple hint:
    - If any empty cell has exactly 1 candidate, return it.
    - Otherwise, solve and return the first differing cell.
    """
    # Naked singles
    for r in range(9):
        for c in range(9):
            if board.grid[r][c] != 0:
                continue
            cands = board.candidates(r, c)
            if len(cands) == 1:
                v = next(iter(cands))
                return Hint(r, c, v, reason="Only possible value for this cell")

    solved = solve(board)
    if solved is None:
        return None

    for r in range(9):
        for c in range(9):
            if board.grid[r][c] == 0:
                return Hint(r, c, solved.grid[r][c], reason="From solved grid")
    return None