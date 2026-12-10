import ctypes
import os
import sys
import time

from models import Coordinate


class ConsoleBoardVisualizer:
    VIEW_SIZE_LIMIT = 13
    VIEW_RADIUS = 5
    FRAME_DELAY_SECONDS = 0.35
    BANNER_TEXT = "THE POWER OF OOP"
    BANNER_FONT = {
        "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
        "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
        "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
        "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
        "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
        "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
        "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
        "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    }

    def __init__(self):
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

    def _render_banner(self):
        for row in range(7):
            letters = []
            for character in self.BANNER_TEXT:
                if character == " ":
                    letters.append("   ")
                else:
                    pattern = self.BANNER_FONT[character][row]
                    letters.append(
                        "".join("#" if pixel == "1" else " " for pixel in pattern)
                    )
            print(self._color(" ".join(letters).rstrip(), "96"))
        print()

    def _render_frame(self, path, path_positions, current, move_number):
        if self.use_ansi:
            print("\033[2J\033[H", end="")
        else:
            print()

        self._render_banner()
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

    def animate(self, path):
        if not path:
            raise ValueError("Cannot animate an empty path.")

        path_positions = set(path)
        for move_number, current in enumerate(path):
            self._render_frame(path, path_positions, current, move_number)
            if move_number < len(path) - 1:
                time.sleep(self.FRAME_DELAY_SECONDS)
