"""define the board coordinates and knight movement rules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Coordinate:
    """an immutable position on the chessboard."""

    x: int
    y: int

    def move_by(self, dx: int, dy: int):
        """return a new coordinate offset from this one."""
        return Coordinate(self.x + dx, self.y + dy)

    def __str__(self):
        return f"[{self.x}, {self.y}]"


class InfiniteChessboard:
    """accept every integer coordinate; the board has no edges."""

    def is_valid(self, coord):
        return isinstance(coord.x, int) and isinstance(coord.y, int)


class KnightPiece:
    """generate the legal destinations for a knight."""

    OFFSETS = (
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1),
    )

    def next_positions(self, current):
        return [current.move_by(dx, dy) for dx, dy in self.OFFSETS]
