"""search for minimum-length knight routes."""

from collections import deque

from models import Coordinate, InfiniteChessboard, KnightPiece


class MinimumKnightMovesSolver:
    """find minimum routes using breadth-first search."""

    def __init__(self, board=None, knight=None):
        self.board = board if board is not None else InfiniteChessboard()
        self.knight = knight if knight is not None else KnightPiece()

    def min_moves(self, start, destination):
        """return the minimum move count, or -1 if no route exists."""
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

    def shortest_path(self, start, destination):
        """return a shortest route including both endpoints, or an empty list."""
        if start == destination:
            return [start]

        queue = deque([start])
        previous = {start: None}

        while queue:
            current = queue.popleft()

            for nxt in self.knight.next_positions(current):
                if nxt == destination:
                    previous[nxt] = current
                    path = [destination]
                    while path[-1] != start:
                        path.append(previous[path[-1]])
                    return list(reversed(path))

                if self.board.is_valid(nxt) and nxt not in previous:
                    previous[nxt] = current
                    queue.append(nxt)

        return []
