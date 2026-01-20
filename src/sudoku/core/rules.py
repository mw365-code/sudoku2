from __future__ import annotations

from typing import Iterable, List, Sequence, Set, Tuple

Coord = Tuple[int, int]


def box_index(row: int, col: int) -> int:
    return (row // 3) * 3 + (col // 3)


def box_start(row: int, col: int) -> Tuple[int, int]:
    return (row // 3) * 3, (col // 3) * 3


def iter_row(row: int) -> Iterable[Coord]:
    for c in range(9):
        yield row, c


def iter_col(col: int) -> Iterable[Coord]:
    for r in range(9):
        yield r, col


def iter_box(row: int, col: int) -> Iterable[Coord]:
    r0, c0 = box_start(row, col)
    for r in range(r0, r0 + 3):
        for c in range(c0, c0 + 3):
            yield r, c


def peers(row: int, col: int) -> Set[Coord]:
    """All coordinates that share row/col/box with (row, col), excluding itself."""
    p: Set[Coord] = set(iter_row(row)) | set(iter_col(col)) | set(iter_box(row, col))
    p.discard((row, col))
    return p


def used_values(grid: Sequence[Sequence[int]], row: int, col: int) -> Set[int]:
    """Values already present in the row/col/box of (row, col), excluding 0."""
    vals: Set[int] = set()
    for r, c in peers(row, col) | {(row, col)}:
        v = grid[r][c]
        if v != 0:
            vals.add(v)
    return vals


def is_valid_move(grid: Sequence[Sequence[int]], row: int, col: int, value: int) -> bool:
    """True if placing value at (row,col) does not conflict with existing values."""
    if value == 0:
        return True
    if not (1 <= value <= 9):
        return False
    # Check row
    for _, c in iter_row(row):
        if c != col and grid[row][c] == value:
            return False
    # Check col
    for r, _ in iter_col(col):
        if r != row and grid[r][col] == value:
            return False
    # Check box
    for r, c in iter_box(row, col):
        if (r, c) != (row, col) and grid[r][c] == value:
            return False
    return True


def find_conflicts(grid: Sequence[Sequence[int]]) -> Set[Coord]:
    """
    Return a set of coordinates that are part of any conflict
    (duplicate value in a row/col/box).
    """
    conflicts: Set[Coord] = set()

    # Rows
    for r in range(9):
        seen: dict[int, List[int]] = {}
        for c in range(9):
            v = grid[r][c]
            if v == 0:
                continue
            seen.setdefault(v, []).append(c)
        for v, cols in seen.items():
            if len(cols) > 1:
                for c in cols:
                    conflicts.add((r, c))

    # Cols
    for c in range(9):
        seen: dict[int, List[int]] = {}
        for r in range(9):
            v = grid[r][c]
            if v == 0:
                continue
            seen.setdefault(v, []).append(r)
        for v, rows in seen.items():
            if len(rows) > 1:
                for r in rows:
                    conflicts.add((r, c))

    # Boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            seen: dict[int, List[Coord]] = {}
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    v = grid[r][c]
                    if v == 0:
                        continue
                    seen.setdefault(v, []).append((r, c))
            for v, coords in seen.items():
                if len(coords) > 1:
                    conflicts.update(coords)

    return conflicts


def is_complete(grid: Sequence[Sequence[int]]) -> bool:
    return all(grid[r][c] != 0 for r in range(9) for c in range(9))


def is_solved(grid: Sequence[Sequence[int]]) -> bool:
    if not is_complete(grid):
        return False
    return len(find_conflicts(grid)) == 0