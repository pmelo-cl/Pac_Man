"""Pure game-logic engine for Pac-Man."""

import random
import time
from typing import Dict, Optional, Tuple

from game.config_loader import GameConfig
from game.ghost import BLINKY, CHASE, CLYDE, ESCAPE, Ghost, INKY, PINKY
from game.maze import Maze
from game.player import Player

DIRECTION_MAP: Dict[str, Tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}
_PERSONALITY_ORDER = (BLINKY, PINKY, INKY, CLYDE)


class GameEngine:
    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.current_level: int = 1
        self.total_levels: int = config.total_levels
        first_level = config.levels[0]
        self.width: int = first_level.width
        self.height: int = first_level.height
        self.maze: Maze = Maze(self.width, self.height, first_level.seed)
        self.level_started_at: float = time.time()
        self.level_max_time: float = config.level_max_time
        self.ghost_count: int = config.ghost_count
        self._spawn_ghosts()
        x, y = self._find_spawn_point()
        self.player: Player = Player(x, y, lives=config.lives)
        self.base_speed = self.player.move_speed
        self.score: int = 0
        self.game_over: bool = False
        self.victory: bool = False
        self.powerup_duration: float = config.powerup_duration
        self.respawn_delay: float = config.respawn_delay
        self.points_per_pacgum = config.points_per_pacgum
        self.points_per_super_pacgum = config.points_per_super_pacgum
        self.points_per_ghost = config.points_per_ghost
        self.cheat_invincible: bool = False
        self.cheat_ghosts_frozen: bool = False
        self.cheat_speed_boost: bool = False

    def change_player_direction(self, direction: str) -> None:
        if direction in DIRECTION_MAP:
            self.player.queue_direction(direction)

    def _update_player_movement(self) -> None:
        if not self.player.is_moving:
            next_dir = self.player.pop_direction()
            if next_dir is not None and self.maze.can_move(
                self.player.x, self.player.y, next_dir
            ):
                self.player.direction = next_dir
        if self.player.is_moving:
            return
        if self.player.direction is None:
            return
        direction = self.player.direction
        if self.maze.can_move(self.player.x, self.player.y, direction):
            dx, dy = DIRECTION_MAP[direction]
            self.player.move(dx, dy)
        else:
            self.player.direction = None

    def _check_collisions(self) -> None:
        for ghost in self.ghosts:
            if self.player.x == ghost.x and self.player.y == ghost.y:
                if ghost.state == CHASE:
                    if not self.cheat_invincible:
                        respawn_x, respawn_y = self._find_spawn_point()
                        self.player.lose_life(respawn_x, respawn_y)
                        self._spawn_ghosts()
                        self.player.is_powered_up = False
                        self.player.powered_up_started = None
                        for g in self.ghosts:
                            g.state = CHASE
                            g.eaten_at = None
                    if self.player.lives <= 0:
                        self.game_over = True
                    return
                if ghost.state == ESCAPE:
                    ghost.get_eaten()
                    self.score += self.points_per_ghost
        eaten = self.maze.eat_pacgum(self.player.x, self.player.y)
        if eaten == "pacgum":
            self.score += self.points_per_pacgum
        elif eaten == "super":
            self.score += self.points_per_super_pacgum
            self.player.start_power_up()
            for ghost in self.ghosts:
                ghost.become_eatable()
        if self.maze.pacgums_remaining() == 0:
            self.advance_level()

    def update(self) -> None:
        if self.game_over or self.victory:
            return
        self.player.update_move()
        for ghost in self.ghosts:
            ghost.update_move()
        self.player.update_animation()

        if time.time() - self.level_started_at > self.level_max_time:
            if not self.cheat_invincible:
                respawn_x, respawn_y = self._find_spawn_point()
                self.player.lose_life(respawn_x, respawn_y)
                if self.player.lives <= 0:
                    self.game_over = True
                    return
                self._spawn_ghosts()
                self.player.is_powered_up = False
                self.player.powered_up_started = None
                for g in self.ghosts:
                    g.state = CHASE
                    g.eaten_at = None
            self.level_started_at = time.time()

        self._update_player_movement()

        if self.player.is_powered_up:
            if not self.player.is_power_up_active(self.powerup_duration):
                for ghost in self.ghosts:
                    if ghost.state == ESCAPE:
                        ghost.state = CHASE

        blinky: Optional[Ghost] = next(
            (g for g in self.ghosts if g.personality == BLINKY), None
        )
        for ghost in self.ghosts:
            ghost.update_respawn(self.respawn_delay)
            if self.cheat_ghosts_frozen:
                continue
            if not ghost.is_moving:
                ref = (
                    (blinky.x, blinky.y)
                    if blinky and blinky is not ghost
                    else (None, None)
                )
                direction = ghost.decide_next_move(
                    self.maze,
                    self.player.x,
                    self.player.y,
                    player_direction=self.player.direction,
                    reference_x=ref[0],
                    reference_y=ref[1],
                )
                if direction is not None:
                    dx, dy = DIRECTION_MAP[direction]
                    ghost.move(dx, dy)

        self._check_collisions()

    def activate_invincibility(self) -> None:
        self.cheat_invincible = not self.cheat_invincible

    def activate_ghost_freeze(self) -> None:
        self.cheat_ghosts_frozen = not self.cheat_ghosts_frozen

    def activate_speed_boost(self) -> None:
        self.cheat_speed_boost = not self.cheat_speed_boost

        if self.cheat_speed_boost:
            self.player.move_speed = self.base_speed * 2
        else:
            self.player.move_speed = self.base_speed

    def skip_level(self) -> None:
        self.advance_level()

    def add_extra_life(self) -> None:
        self.player.lives += 1

    def _spawn_ghosts(self) -> None:
        count = self.ghost_count
        corners = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]
        self.ghosts = []
        for i, (cx, cy) in enumerate(corners[:count]):
            if not self.maze.is_walkable(cx, cy):
                for radius in range(1, max(self.width, self.height)):
                    found = False
                    for dx in range(-radius, radius + 1):
                        for dy in range(-radius, radius + 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < self.width and 0 <= ny < self.height:
                                if self.maze.is_walkable(nx, ny):
                                    cx, cy = nx, ny
                                    found = True
                                    break
                        if found:
                            break
                    if found:
                        break
            self.ghosts.append(Ghost(cx, cy, cx, cy, _PERSONALITY_ORDER[i]))

    def _find_spawn_point(self) -> Tuple[int, int]:
        cx, cy = self.width // 2, self.height // 2
        if self.maze.is_walkable(cx, cy):
            return cx, cy
        for radius in range(1, max(self.width, self.height)):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        if self.maze.is_walkable(nx, ny):
                            return nx, ny
        return 1, 1

    def advance_level(self) -> None:
        self.current_level += 1
        if self.current_level > self.total_levels:
            self.victory = True
            return
        level_index = min(self.current_level - 1, len(self.config.levels) - 1)
        level_cfg = self.config.levels[level_index]
        seed = level_cfg.seed if level_cfg.seed else random.randint(1,
                                                                    1_000_000)
        self.width, self.height = level_cfg.width, level_cfg.height
        self.maze = Maze(self.width, self.height, seed)
        self.level_started_at = time.time()
        self.player.x, self.player.y = self._find_spawn_point()
        self._spawn_ghosts()
        self.victory = False
