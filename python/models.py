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
