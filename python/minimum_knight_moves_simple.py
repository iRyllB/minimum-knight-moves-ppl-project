"""calculate the minimum knight moves on an infinite chessboard."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Coordinate:
    """store one integer position on the chessboard."""

    x: int
    y: int

    def move_by(self, dx, dy):
        """return a new coordinate after applying an offset."""
        return Coordinate(self.x + dx, self.y + dy)

    def __str__(self):
        return f"[{self.x}, {self.y}]"


class InfiniteChessboard:
    """accept any position with integer coordinates."""

    def contains(self, coordinate):
        return isinstance(coordinate.x, int) and isinstance(coordinate.y, int)


class Knight:
    """list the eight positions a knight can reach in one move."""

    OFFSETS = (
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1),
    )

    def next_positions(self, current):
        return [current.move_by(dx, dy) for dx, dy in self.OFFSETS]


class MinimumKnightMovesSolver:
    """find the shortest route with breadth-first search."""

    def __init__(self):
        self.board = InfiniteChessboard()
        self.knight = Knight()

    def min_moves(self, start, destination):
        """return the minimum move count, or -1 if no route exists."""
        if start == destination:
            return 0

        # breadth-first search explores all positions one move at a time.
        queue = deque([(start, 0)])
        visited = {start}

        while queue:
            current, moves = queue.popleft()

            for next_position in self.knight.next_positions(current):
                if next_position == destination:
                    return moves + 1

                if (self.board.contains(next_position)
                        and next_position not in visited):
                    visited.add(next_position)
                    queue.append((next_position, moves + 1))

        return -1


def parse_coordinate(text, default=None):
    """parse a coordinate written as '[x, y]' or 'x, y'."""
    cleaned = text.strip()
    if not cleaned:
        if default is not None:
            return default
        raise ValueError("Coordinate cannot be empty.")

    # square brackets are optional.
    if cleaned.startswith("[") and cleaned.endswith("]"):
        cleaned = cleaned[1:-1]

    parts = cleaned.replace(",", " ").split()
    if len(parts) != 2:
        raise ValueError("Enter a coordinate in [x, y] or x, y format.")

    return Coordinate(int(parts[0]), int(parts[1]))


def main():
    """read two coordinates and print the minimum move count."""
    print("Minimum Knight Moves on an Infinite Chessboard")

    try:
        start_text = input("Starting coordinate [x, y] (Enter for [0, 0]): ")
        start = parse_coordinate(start_text, default=Coordinate(0, 0))

        destination_text = input("Destination coordinate [x, y]: ")
        destination = parse_coordinate(destination_text)
    except ValueError as error:
        print(f"Input error: {error}")
        return

    moves = MinimumKnightMovesSolver().min_moves(start, destination)
    print(f"Minimum moves from {start} to {destination}: {moves}")


if __name__ == "__main__":
    main()
