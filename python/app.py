"""handle input and coordinate the knight-move workflow."""

from models import Coordinate
from solver import MinimumKnightMovesSolver
from visualizer import ConsoleBoardVisualizer


class CoordinateInputParser:
    """parse user-entered board coordinates."""

    @staticmethod
    def parse_coordinate(text, default=None):
        """accept '[x, y]' or 'x, y', with an optional default."""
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
    """run the solver and optionally animate its route."""

    DEFAULT_START = Coordinate(0, 0)

    def __init__(self, solver=None, parser=None, visualizer=None):
        self.solver = solver if solver is not None else MinimumKnightMovesSolver()
        self.parser = parser if parser is not None else CoordinateInputParser()
        self.visualizer = (
            visualizer if visualizer is not None else ConsoleBoardVisualizer()
        )

    def run_interactive(self):
        """collect coordinates and display the selected result."""
        print("=== Minimum Knight's Moves (Infinite Board) ===")

        while True:
            mode = input("Choose [s]imulation or [q]uick result: ").strip().lower()
            if mode in ("s", "simulation", "simulation mode"):
                simulation = True
                break
            if mode in ("q", "quick", "quick result", "r", "real-time", "real time"):
                simulation = False
                break
            print("Please enter 's' for simulation or 'q' for a quick result.")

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
            self.visualizer.animate(path)
            moves = len(path) - 1
        else:
            moves = self.solver.min_moves(start, destination)

        print(f"Minimum moves: {moves}")


def main():
    """start the interactive application."""
    app = KnightMovesApp()
    try:
        app.run_interactive()
    except ValueError as err:
        print(f"Input error: {err}")
