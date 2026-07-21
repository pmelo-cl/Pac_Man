"""Pac-Man player entity."""

import time
from collections import deque
from typing import Optional, Tuple


class Player:
    """Represents the Pac-Man player entity."""

    def __init__(self, x: int, y: int, lives: int = 3) -> None:
        self.x: int = x
        self.y: int = y
        self.lives: int = lives
        self.direction: Optional[str] = None
        self.is_powered_up: bool = False
        self.powered_up_started: Optional[float] = None

        self.is_moving: bool = False
        self.move_progress: float = 0.0
        self.from_x: float = float(x)
        self.from_y: float = float(y)
        self.to_x: float = float(x)
        self.to_y: float = float(y)
        self.render_x: float = float(x)
        self.render_y: float = float(y)
        self.move_speed: float = 0.06

        self.input_buffer: deque[Tuple[str, float]] = deque()
        self.buffer_timeout: float = 0.3

        self.mouth_phase: float = 0.0
        self.mouth_direction: int = 1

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

    def update_animation(self) -> None:
        speed = 0.04
        self.mouth_phase += speed * self.mouth_direction
        if self.mouth_phase >= 1.0:
            self.mouth_phase = 1.0
            self.mouth_direction = -1
        elif self.mouth_phase <= 0.0:
            self.mouth_phase = 0.0
            self.mouth_direction = 1

    def queue_direction(self, direction: str) -> None:
        self.input_buffer.append((direction, time.time()))
        self._clean_buffer()

    def pop_direction(self) -> Optional[str]:
        self._clean_buffer()
        if self.input_buffer:
            return self.input_buffer.popleft()[0]
        return None

    def _clean_buffer(self) -> None:
        now = time.time()
        while (
            self.input_buffer and (
                now - self.input_buffer[0][1]) > self.buffer_timeout
        ):
            self.input_buffer.popleft()

    def has_pending_input(self) -> bool:
        self._clean_buffer()
        return bool(self.input_buffer)

    def lose_life(self, respawn_x: int, respawn_y: int) -> None:
        self.lives -= 1
        self.x = respawn_x
        self.y = respawn_y
        self.render_x = float(respawn_x)
        self.render_y = float(respawn_y)
        self.from_x = float(respawn_x)
        self.from_y = float(respawn_y)
        self.to_x = float(respawn_x)
        self.to_y = float(respawn_y)
        self.is_moving = False
        self.move_progress = 0.0
        self.input_buffer.clear()

    def start_power_up(self) -> None:
        self.is_powered_up = True
        self.powered_up_started = time.time()

    def is_power_up_active(self, duration: float) -> bool:
        if not self.powered_up_started:
            return False
        if time.time() - self.powered_up_started > duration:
            self.is_powered_up = False
            return False
        return True
