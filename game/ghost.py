"""Ghost enemy entity with distinct chase personalities."""

import time
from typing import Dict, Optional, Tuple

from game.maze import Maze

CHASE = "CHASE"
ESCAPE = "ESCAPE"
RESPAWN = "RESPAWN"

BLINKY = "BLINKY"
PINKY = "PINKY"
INKY = "INKY"
CLYDE = "CLYDE"

_PERSONALITIES = (BLINKY, PINKY, INKY, CLYDE)
_FACING_DELTA: Dict[str, Tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}
_AMBUSH_TILES = 4
_CLYDE_FLEE_DISTANCE = 8


class Ghost:
    def __init__(
        self, x: int, y: int, home_x: int, home_y: int,
        personality: str = BLINKY
    ) -> None:
        self.x: int = x
        self.y: int = y
        self.home_x: int = home_x
        self.home_y: int = home_y
        self.state: str = CHASE
        self.eaten_at: Optional[float] = None
        self.personality: str = (
            personality if personality in _PERSONALITIES else BLINKY)

        self.is_moving: bool = False
        self.move_progress: float = 0.0
        self.from_x: float = float(x)
        self.from_y: float = float(y)
        self.to_x: float = float(x)
        self.to_y: float = float(y)
        self.render_x: float = float(x)
        self.render_y: float = float(y)
        self.move_speed: float = 0.05

    def move(self, dx: int, dy: int) -> None:
        if self.is_moving:
            return
        self.from_x = float(self.x)
        self.from_y = float(self.y)
        self.to_x = float(self.x + dx)
        self.to_y = float(self.y + dy)
        self.is_moving = True
        self.move_progress = 0.0

    def update_move(self) -> bool:
        if not self.is_moving:
            return False
        self.move_progress += self.move_speed
        if self.move_progress >= 1.0:
            self.move_progress = 1.0
            self.x = int(self.to_x)
            self.y = int(self.to_y)
            self.render_x = self.to_x
            self.render_y = self.to_y
            self.is_moving = False
            return True
        else:
            self.render_x = (
                self.from_x + (self.to_x - self.from_x) * self.move_progress)
            self.render_y = (
                self.from_y + (self.to_y - self.from_y) * self.move_progress)
            return False

    def become_eatable(self) -> None:
        self.state = ESCAPE

    def get_eaten(self) -> None:
        self.state = RESPAWN
        self.eaten_at = time.time()
        self.x = self.home_x
        self.y = self.home_y
        self.render_x = float(self.home_x)
        self.render_y = float(self.home_y)
        self.from_x = float(self.home_x)
        self.from_y = float(self.home_y)
        self.to_x = float(self.home_x)
        self.to_y = float(self.home_y)
        self.is_moving = False

    def update_respawn(self, respawn_delay: float) -> None:
        if self.state != RESPAWN or self.eaten_at is None:
            return
        if time.time() - self.eaten_at > respawn_delay:
            self.x = self.home_x
            self.y = self.home_y
            self.render_x = float(self.home_x)
            self.render_y = float(self.home_y)
            self.from_x = float(self.home_x)
            self.from_y = float(self.home_y)
            self.to_x = float(self.home_x)
            self.to_y = float(self.home_y)
            self.is_moving = False
            self.state = CHASE
            self.eaten_at = None

    def _chase_target(
        self,
        player_x: int,
        player_y: int,
        player_direction: Optional[str],
        reference_x: Optional[int],
        reference_y: Optional[int],
    ) -> Tuple[int, int]:
        if self.personality == PINKY:
            dx, dy = _FACING_DELTA.get(player_direction or "", (0, 0))
            return player_x + dx * _AMBUSH_TILES, player_y + dy * _AMBUSH_TILES
        if (
            self.personality == INKY
            and reference_x is not None
            and reference_y is not None
        ):
            mid_x = player_x + (player_x - reference_x)
            mid_y = player_y + (player_y - reference_y)
            return mid_x, mid_y
        if self.personality == CLYDE:
            distance = abs(self.x - player_x) + abs(self.y - player_y)
            if distance <= _CLYDE_FLEE_DISTANCE:
                return self.home_x, self.home_y
            return player_x, player_y
        return player_x, player_y

    def decide_next_move(
        self,
        maze: Maze,
        player_x: int,
        player_y: int,
        player_direction: Optional[str] = None,
        reference_x: Optional[int] = None,
        reference_y: Optional[int] = None,
    ) -> Optional[str]:
        if self.is_moving:
            return None
        if self.state == CHASE:
            target_x, target_y = self._chase_target(
                player_x, player_y, player_direction, reference_x, reference_y
            )
            target_x = min(max(target_x, 0), maze.width - 1)
            target_y = min(max(target_y, 0), maze.height - 1)
        elif self.state == ESCAPE:
            corners = [
                (0, 0),
                (maze.width - 1, 0),
                (0, maze.height - 1),
                (maze.width - 1, maze.height - 1),
            ]
            best_corner = corners[0]
            best_dist = -1
            for cx, cy in corners:
                dist = abs(cx - player_x) + abs(cy - player_y)
                if dist > best_dist:
                    best_dist = dist
                    best_corner = (cx, cy)
            target_x, target_y = best_corner
        else:  # RESPAWN
            target_x, target_y = self.home_x, self.home_y
        path = maze.find_path(self.x, self.y, target_x, target_y)
        if not path:
            return None
        return path[0]
