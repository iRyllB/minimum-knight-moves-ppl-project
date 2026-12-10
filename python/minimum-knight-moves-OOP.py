from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Coordinate:
    x: int
    y: int

    def move_by(self, dx: int, dy: int):
        return Coordinate(self.x + dx, self.y + dy)

    def __str__(self):
        return f"[{self.x}, {self.y}]"


class InfiniteChessboard:
    def is_valid(self, coord):
        return isinstance(coord.x, int) and isinstance(coord.y, int)


class KnightPiece:
    OFFSETS = (
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1),
    )

    def next_positions(self, current):
        return [current.move_by(dx, dy) for dx, dy in self.OFFSETS]


class MinimumKnightMovesSolver:
    def __init__(self, board=None, knight=None):
        self.board = board if board is not None else InfiniteChessboard()
        self.knight = knight if knight is not None else KnightPiece()

    def min_moves(self, start, destination):
        if start == destination:
            return 0

        queue = deque([(start, 0)])
        visited = {start}

        while queue:
            current, steps = queue.popleft()
            next_steps = steps + 1

            for nxt in self.knight.next_positions(current):
                if nxt == destination:
                    return next_steps

                if self.board.is_valid(nxt) and nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, next_steps))

        return -1


class CoordinateInputParser:
    @staticmethod
    def parse_coordinate(text, default=None):
        cleaned = text.strip()
        if not cleaned:
            if default is not None:
                return default
            raise ValueError("Coordinate cannot be empty.")

        if cleaned.startswith("[") and cleaned.endswith("]"):
            cleaned = cleaned[1:-1]

        parts = cleaned.replace(",", " ").split()
        if len(parts) != 2:
            raise ValueError("Expected coordinate in [x, y] or x, y format.")

        return Coordinate(int(parts[0]), int(parts[1]))


class KnightMovesApp:
    DEFAULT_START = Coordinate(0, 0)

    def __init__(self, solver=None, parser=None):
        self.solver = solver if solver is not None else MinimumKnightMovesSolver()
        self.parser = parser if parser is not None else CoordinateInputParser()

    def run_interactive(self):
        print("=== Minimum Knight's Moves (Infinite Board) ===")

        raw_start = input("Enter starting coordinate [x, y] (press Enter for [0, 0]): ")
        start = self.parser.parse_coordinate(raw_start, default=self.DEFAULT_START)
        print(f"Starting coordinate: {start}")

        raw_dest = input("Enter destination coordinate [x, y]: ")
        destination = self.parser.parse_coordinate(raw_dest)
        print(f"Destination coordinate: {destination}")

        moves = self.solver.min_moves(start, destination)
        print(f"Minimum moves: {moves}")


if __name__ == "__main__":
    app = KnightMovesApp()
    try:
        app.run_interactive()
    except ValueError as err:
        print(f"Input error: {err}")