from src.sudoku.core.board import Board
from src.sudoku.core.solver import next_hint, solve
from src.sudoku.core.history import History
from src.sudoku.core.commands import PlaceValueCommand

PUZZLE = (
    "53..7...."
    "6..195..."
    ".98....6."
    "8...6...3"
    "4..8.3..1"
    "7...2...6"
    ".6....28."
    "...419..5"
    "....8..79"
)

def get_history(b):
    # ---- undo / redo test ----
    history = History()
    history.execute(b, PlaceValueCommand(0, 2, 4))
    print("\nAfter move (0,2) = 4:")
    print(b.pretty())
    history.undo(b)
    print("\nAfter undo:")
    print(b.pretty())
    history.redo(b)
    print("\nAfter redo:")
    print(b.pretty())
    # --------------------------
    h = next_hint(b)
    print("\nHint:", h)


def main() -> None:
    b = Board.from_string(PUZZLE)

    print("Puzzle:")
    print(b.pretty())

    get_history(b)

    solved = solve(b)
    if solved:
        print("\nSolved:")
        print(solved.pretty())


if __name__ == "__main__":
    main()