"""Maze wrapper around the assigned A-Maze-ing ``mazegenerator`` package."""

from collections import deque
from typing import Dict, Tuple

from mazegenerator import MazeGenerator

WALL = 15
DIRECTIONS: Dict[str, Tuple[int, int, int]] = {
    "N": (0, -1, 1),
    "E": (1, 0, 2),
    "S": (0, 1, 4),
    "W": (-1, 0, 8),
}


class Maze:
    def __init__(self, width: int, height: int, seed: int = 0) -> None:
        self._width = width
        self._height = height
        try:
            self._generator = MazeGenerator(
                size=(width, height), perfect=False, seed=seed
            )
            self._grid: list[list[int]] = self._generator.maze
            self._path_grid: list[list[int]] = self._generator._path
            self._init_pacgums()
        except Exception as exc:
            raise RuntimeError(f"Maze generation failed: {exc}") from exc

    def can_move(self, x: int, y: int, direction: str) -> bool:
        if direction not in DIRECTIONS:
            return False
        if x < 0 or x >= self._width or y < 0 or y >= self._height:
            return False
        _, _, bit = DIRECTIONS[direction]
        return (self._grid[y][x] & bit) == 0

    def is_wall(self, x: int, y: int) -> bool:
        if x < 0 or y < 0 or x >= self._width or y >= self._height:
            return True
        return self._path_grid[y][x] == 0

    def wall_bits(self, x: int, y: int) -> int:
        if 0 <= x < self._width and 0 <= y < self._height:
            return self._grid[y][x]
        return 0

    def is_closed_cell(self, x: int, y: int) -> bool:
        return self.wall_bits(x, y) == 15

    def is_walkable(self, x: int, y: int) -> bool:
        return not self.is_wall(x, y)

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    def _init_pacgums(self) -> None:
        self._pacgums: set[Tuple[int, int]] = set()
        self._super_pacgums: set[Tuple[int, int]] = set()
        for y in range(self._height):
            for x in range(self._width):
                if self.is_walkable(x, y) and not self.is_closed_cell(x, y):
                    self._pacgums.add((x, y))
        corners = [
            (0, 0),
            (self._width - 1, 0),
            (0, self._height - 1),
            (self._width - 1, self._height - 1),
        ]
        for cx, cy in corners:
            if (cx, cy) in self._pacgums and not self.is_closed_cell(cx, cy):
                self._pacgums.discard((cx, cy))
                self._super_pacgums.add((cx, cy))

    def eat_pacgum(self, x: int, y: int) -> str:
        if (x, y) in self._super_pacgums:
            self._super_pacgums.discard((x, y))
            return "super"
        if (x, y) in self._pacgums:
            self._pacgums.discard((x, y))
            return "pacgum"
        return "none"

    def pacgums_remaining(self) -> int:
        return len(self._pacgums)

    def pacgum_positions(self) -> set[Tuple[int, int]]:
        return set(self._pacgums)

    def super_pacgum_positions(self) -> set[Tuple[int, int]]:
        return set(self._super_pacgums)

    def find_path(
        self, start_x: int, start_y: int, target_x: int, target_y: int
    ) -> str:
        if not (0 <= target_x < self._width and 0 <= target_y < self._height):
            return ""
        visited = [[False] * self._width for _ in range(self._height)]
        prev: Dict[Tuple[int, int], Tuple[Tuple[int, int], str]] = {}
        queue: deque[Tuple[int, int]] = deque([(start_x, start_y)])
        visited[start_y][start_x] = True
        while queue:
            x, y = queue.popleft()
            if (x, y) == (target_x, target_y):
                break
            for direction, (dx, dy, _bit) in DIRECTIONS.items():
                if self.can_move(x, y, direction):
                    nx, ny = x + dx, y + dy
                    if (
                        0 <= nx < self._width
                        and 0 <= ny < self._height
                        and not visited[ny][nx]
                    ):
                        visited[ny][nx] = True
                        prev[(nx, ny)] = ((x, y), direction)
                        queue.append((nx, ny))
        if not visited[target_y][target_x]:
            return ""
        path = []
        current = (target_x, target_y)
        while current != (start_x, start_y):
            previous, direction = prev[current]
            path.append(direction)
            current = previous
        path.reverse()
        return "".join(path)
