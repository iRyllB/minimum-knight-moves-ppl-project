import ctypes
import os
import sys
import time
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

    def shortest_path(self, start, destination):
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
    VIEW_SIZE_LIMIT = 13
    VIEW_RADIUS = 5
    FRAME_DELAY_SECONDS = 0.35

    def __init__(self, solver=None, parser=None):
        self.solver = solver if solver is not None else MinimumKnightMovesSolver()
        self.parser = parser if parser is not None else CoordinateInputParser()
        self.use_ansi = self._enable_ansi()

    @staticmethod
    def _enable_ansi():
        if not sys.stdout.isatty():
            return False
        if os.name != "nt":
            return True

        kernel32 = ctypes.windll.kernel32
        kernel32.GetStdHandle.restype = ctypes.c_void_p
        kernel32.GetStdHandle.argtypes = [ctypes.c_uint32]
        kernel32.GetConsoleMode.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        kernel32.SetConsoleMode.argtypes = [ctypes.c_void_p, ctypes.c_uint32]

        output_handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(output_handle, ctypes.byref(mode)):
            return False

        return bool(kernel32.SetConsoleMode(output_handle, mode.value | 0x0004))

    def _color(self, text, code):
        if not self.use_ansi:
            return text
        return f"\033[{code}m{text}\033[0m"

    def _render_frame(self, path, path_positions, current, move_number):
        if self.use_ansi:
            print("\033[2J\033[H", end="")
        else:
            print()

        destination = path[-1]
        print(f"Knight's shortest path: move {move_number}/{len(path) - 1}")

        path_min_x = min(position.x for position in path)
        path_max_x = max(position.x for position in path)
        path_min_y = min(position.y for position in path)
        path_max_y = max(position.y for position in path)
        path_width = path_max_x - path_min_x + 3
        path_height = path_max_y - path_min_y + 3

        if (path_width <= self.VIEW_SIZE_LIMIT
                and path_height <= self.VIEW_SIZE_LIMIT):
            min_x, max_x = path_min_x - 1, path_max_x + 1
            min_y, max_y = path_min_y - 1, path_max_y + 1
        else:
            min_x = current.x - self.VIEW_RADIUS
            max_x = current.x + self.VIEW_RADIUS
            min_y = current.y - self.VIEW_RADIUS
            max_y = current.y + self.VIEW_RADIUS

        columns = list(range(min_x, max_x + 1))
        rows = list(range(max_y, min_y - 1, -1))
        cell_width = max(3, max(len(str(column)) for column in columns) + 2)
        label_width = max(len(str(row)) for row in rows)

        for y in rows:
            cells = []
            for x in columns:
                position = Coordinate(x, y)
                if position == current:
                    symbol, color = "K", "96"
                elif position == path[0]:
                    symbol, color = "S", "92"
                elif position == destination:
                    symbol, color = "D", "91"
                elif position in path_positions:
                    symbol, color = "*", "93"
                else:
                    symbol, color = ".", "90"
                cell = f" {symbol} ".center(cell_width)
                cells.append(self._color(cell, color))
            print(f"{y:>{label_width}} " + "".join(cells))

        x_labels = "".join(f"{column:^{cell_width}}" for column in columns)
        print(" " * (label_width + 1) + x_labels)
        print(
            f"{self._color('K', '96')} knight  "
            f"{self._color('S', '92')} start  "
            f"{self._color('D', '91')} destination  "
            f"{self._color('*', '93')} route"
        )

    def _simulate(self, path):
        path_positions = set(path)
        for move_number, current in enumerate(path):
            self._render_frame(path, path_positions, current, move_number)
            if move_number < len(path) - 1:
                time.sleep(self.FRAME_DELAY_SECONDS)

    def run_interactive(self):
        print("=== Minimum Knight's Moves (Infinite Board) ===")

        while True:
            mode = input("Choose [s]imulation mode or [r]eal time: ").strip().lower()
            if mode in ("s", "simulation", "simulation mode"):
                simulation = True
                break
            if mode in ("r", "real-time", "real time"):
                simulation = False
                break
            print("Please enter 's' for simulation or 'r' for real-time.")

        raw_start = input("Enter starting coordinate [x, y] (press Enter for [0, 0]): ")
        start = self.parser.parse_coordinate(raw_start, default=self.DEFAULT_START)
        print(f"Starting coordinate: {start}")

        raw_dest = input("Enter destination coordinate [x, y]: ")
        destination = self.parser.parse_coordinate(raw_dest)
        print(f"Destination coordinate: {destination}")

        if simulation:
            path = self.solver.shortest_path(start, destination)
            if not path:
                print("No path found.")
                return
            self._simulate(path)
            moves = len(path) - 1
        else:
            moves = self.solver.min_moves(start, destination)

        print(f"Minimum moves: {moves}")


if __name__ == "__main__":
    app = KnightMovesApp()
    try:
        app.run_interactive()
    except ValueError as err:
        print(f"Input error: {err}")