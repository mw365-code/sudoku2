from __future__ import annotations

from collections import deque
from typing import Deque

from .board import Board
from .commands import Command


class History:
    """
    Undo/redo manager for Sudoku commands.
    """

    def __init__(self) -> None:
        self._undo_stack: Deque[Command] = deque()
        self._redo_stack: Deque[Command] = deque()

    def execute(self, board: Board, command: Command) -> None:
        """
        Apply a command and push it onto the undo stack.
        Clears redo history.
        """
        command.apply(board)
        self._undo_stack.append(command)
        self._redo_stack.clear()

    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def undo(self, board: Board) -> None:
        if not self._undo_stack:
            return
        cmd = self._undo_stack.pop()
        cmd.undo(board)
        self._redo_stack.append(cmd)

    def redo(self, board: Board) -> None:
        if not self._redo_stack:
            return
        cmd = self._redo_stack.pop()
        cmd.apply(board)
        self._undo_stack.append(cmd)

    def clear(self) -> None:
        self._undo_stack.clear()
        self._redo_stack.clear()