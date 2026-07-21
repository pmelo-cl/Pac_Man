"""Pygame presentation layer for the Pac-Man game."""

import math
import time
from typing import Tuple, List, Dict, Any

import pygame

from game.config_loader import GameConfig
from game.engine import GameEngine
from game.ghost import ESCAPE, Ghost
from game.highscore import HighscoreTable

CELL_SIZE = 24
HUD_HEIGHT = 40
BG_COLOR = (0, 0, 0)
WALL_COLOR = (33, 33, 222)
PACGUM_COLOR = (255, 255, 200)
SUPER_COLOR = (255, 215, 0)
PLAYER_COLOR = (255, 255, 0)
GHOST_COLORS = {
    "BLINKY": (220, 40, 40),
    "PINKY": (255, 140, 200),
    "INKY": (60, 200, 255),
    "CLYDE": (255, 165, 60),
}
ESCAPE_COLOR = (60, 60, 220)
TEXT_COLOR = (255, 255, 255)
ACCENT_COLOR = (255, 215, 0)
CLOSED_CELL_COLOR = (50, 50, 100)
MENU = "MENU"
INSTRUCTIONS = "INSTRUCTIONS"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
ENTER_NAME = "ENTER_NAME"
GAME_OVER = "GAME_OVER"
VICTORY = "VICTORY"
CHEAT_MENU = "CHEAT_MENU"

KEY_DIRECTIONS = {
    pygame.K_UP: "N",
    pygame.K_w: "N",
    pygame.K_DOWN: "S",
    pygame.K_s: "S",
    pygame.K_LEFT: "W",
    pygame.K_a: "W",
    pygame.K_RIGHT: "E",
    pygame.K_d: "E",
}
DIR_ANGLE = {"N": -math.pi / 2, "E": 0, "S": math.pi / 2, "W": math.pi}


class PacmanGame:
    def __init__(self, config: GameConfig) -> None:
        pygame.init()
        pygame.display.set_caption("Pac-Man")
        self.config = config
        self.highscores = HighscoreTable(config.highscore_filename)
        self.engine: GameEngine = GameEngine(config)
        self.screen = pygame.display.set_mode(self._window_size())
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("couriernew", 20, bold=True)
        self.big_font = pygame.font.SysFont("couriernew", 36, bold=True)
        self.small_font = pygame.font.SysFont("couriernew", 16, bold=True)
        self.state = MENU
        self.name_input = ""
        self.running = True
        self.cheat_defs: List[Dict[str, Any]] = []
        self._build_cheat_buttons()
        self._previous_state = PLAYING

    def _window_size(self) -> Tuple[int, int]:
        return (
            self.engine.width * CELL_SIZE,
            self.engine.height * CELL_SIZE + HUD_HEIGHT,
        )

    def run(self) -> None:
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(60)
        pygame.quit()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == CHEAT_MENU:
                    self._handle_cheat_click(event.pos)

    def _handle_keydown(self, event: pygame.event.Event) -> None:
        key = event.key
        if self.state == MENU:
            self._handle_menu_key(key)
        elif self.state == INSTRUCTIONS:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.state = MENU
        elif self.state == PLAYING:
            self._handle_playing_key(key)
        elif self.state == PAUSED:
            self._handle_paused_key(key)
        elif self.state == ENTER_NAME:
            self._handle_name_key(event)
        elif self.state in (GAME_OVER, VICTORY):
            if key == pygame.K_RETURN:
                self.state = MENU
        elif self.state == CHEAT_MENU:
            if key == pygame.K_ESCAPE:
                self._close_cheat_menu()

    def _handle_menu_key(self, key: int) -> None:
        if key == pygame.K_SPACE:
            self.engine = GameEngine(self.config)
            self.screen = pygame.display.set_mode(self._window_size())
            self.state = PLAYING
        elif key == pygame.K_i:
            self.state = INSTRUCTIONS
        elif key == pygame.K_ESCAPE:
            self.running = False

    def _handle_playing_key(self, key: int) -> None:
        if key in KEY_DIRECTIONS:
            self.engine.change_player_direction(KEY_DIRECTIONS[key])
        elif key in (pygame.K_p, pygame.K_ESCAPE):
            self.state = PAUSED
        elif key == pygame.K_F1:
            self.engine.activate_invincibility()
        elif key == pygame.K_F2:
            self.engine.activate_ghost_freeze()
        elif key == pygame.K_F3:
            self.engine.skip_level()
        elif key == pygame.K_F4:
            self.engine.add_extra_life()
        elif key == pygame.K_F5:
            self.engine.activate_speed_boost()
        elif key in (pygame.K_c, pygame.K_F6):
            self._open_cheat_menu()

    def _handle_paused_key(self, key: int) -> None:
        if key in (pygame.K_p, pygame.K_RETURN):
            self.state = PLAYING
        elif key == pygame.K_ESCAPE:
            self.state = MENU

    def _handle_name_key(self, event: pygame.event.Event) -> None:
        key = event.key
        if key == pygame.K_RETURN:
            self.highscores.add(self.name_input or "PLAYER", self.engine.score)
            self.name_input = ""
            self.state = MENU
        elif key == pygame.K_BACKSPACE:
            self.name_input = self.name_input[:-1]
        else:
            unicode_char = event.unicode
            if (
                unicode_char
                and len(unicode_char) == 1
                and len(self.name_input) < 10
            ):
                if unicode_char.isalnum() or unicode_char == " ":
                    self.name_input += unicode_char.upper()

    def _open_cheat_menu(self) -> None:
        self._previous_state = self.state
        self._build_cheat_buttons()
        self.state = CHEAT_MENU

    def _close_cheat_menu(self) -> None:
        self.state = (
            self._previous_state if hasattr(self,
                                            "_previous_state") else PLAYING
        )

    def _handle_cheat_click(self, pos: Tuple[int, int]) -> None:
        for btn in self.cheat_defs:
            rect = btn.get("rect")
            if rect and rect.collidepoint(pos):
                btn["action"]()
                if self.state == CHEAT_MENU:
                    self._build_cheat_buttons()
                break

    def _skip_level_and_close(self) -> None:
        self.engine.skip_level()
        self._close_cheat_menu()

    def _build_cheat_buttons(self) -> None:
        self.cheat_defs = [
            {
                "text": "Invincibility",
                "toggle": True,
                "action": self.engine.activate_invincibility,
            },
            {
                "text": "Freeze Ghosts",
                "toggle": True,
                "action": self.engine.activate_ghost_freeze,
            },
            {
                "text": "Speed Boost",
                "toggle": True,
                "action": self.engine.activate_speed_boost,
            },
            {
                "text": "Skip Level",
                "toggle": False,
                "action": self._skip_level_and_close,
            },
            {
                "text": "Extra Life",
                "toggle": False,
                "action": self.engine.add_extra_life,
            },
            {"text": "Close", "toggle": False,
             "action": self._close_cheat_menu},
        ]
        for btn in self.cheat_defs:
            btn["rect"] = None

    def _update(self) -> None:
        if self.state != PLAYING:
            return
        self.engine.update()
        expected_width = self.engine.width * CELL_SIZE
        expected_height = self.engine.height * CELL_SIZE + HUD_HEIGHT
        if (
            self.screen.get_width() != expected_width
            or self.screen.get_height() != expected_height
        ):
            self.screen = pygame.display.set_mode((expected_width,
                                                   expected_height))
        if self.engine.game_over or self.engine.victory:
            self.state = ENTER_NAME

    def _draw(self) -> None:
        self.screen.fill(BG_COLOR)
        if self.state == MENU:
            self._draw_menu()
        elif self.state == INSTRUCTIONS:
            self._draw_instructions()
        elif self.state == PLAYING:
            self._draw_game()
        elif self.state == PAUSED:
            self._draw_game()
            self._draw_pause_overlay()
        elif self.state == ENTER_NAME:
            self._draw_name_entry()
        elif self.state in (GAME_OVER, VICTORY):
            self._draw_end_screen(
                "GAME OVER" if self.state == GAME_OVER else "VICTORY!"
            )
        elif self.state == CHEAT_MENU:
            self._draw_game()
            self._draw_cheat_menu()
        pygame.display.flip()

    def _draw_menu(self) -> None:
        title = self.big_font.render("PAC-MAN", True, ACCENT_COLOR)
        self.screen.blit(
            title, title.get_rect(center=(self.screen.get_width() // 2, 60))
        )
        prompt = self.font.render(
            "Push SPACE to play  |  I for instructions", True, TEXT_COLOR
        )
        self.screen.blit(
            prompt, prompt.get_rect(center=(self.screen.get_width() // 2, 110))
        )
        header = self.font.render("Highscores:", True, ACCENT_COLOR)
        self.screen.blit(header, (40, 150))
        for idx, entry in enumerate(self.highscores.top()):
            txt = f"{idx+1}. {entry.name} - {entry.score} pts"
            line = self.font.render(txt, True, TEXT_COLOR)
            self.screen.blit(line, (40, 180 + idx * 22))

    def _draw_instructions(self) -> None:
        lines = [
            "Arrow keys / WASD: move",
            "P or ESC: pause",
            "F1: invincibility  F2: freeze ghosts",
            "F3: skip level     F4: extra life",
            "F5: speed boost",
            "C or F6: cheat menu",
            "",
            "Eat every pacgum to clear a level.",
            "Super-pacgums let you eat ghosts!",
            "",
            "Press ESC or ENTER to go back.",
        ]
        for i, txt in enumerate(lines):
            rendered = self.font.render(txt, True, TEXT_COLOR)
            self.screen.blit(rendered, (40, 40 + i * 26))

    def _draw_game(self) -> None:
        maze = self.engine.maze
        wall_thickness = 3
        for y in range(self.engine.height):
            for x in range(self.engine.width):
                bits = maze.wall_bits(x, y)
                if bits == 15:
                    pygame.draw.rect(
                        self.screen,
                        CLOSED_CELL_COLOR,
                        (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                    )
                if bits & 1:
                    pygame.draw.line(
                        self.screen,
                        WALL_COLOR,
                        (x * CELL_SIZE, y * CELL_SIZE),
                        (x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE),
                        wall_thickness,
                    )
                if bits & 4:
                    pygame.draw.line(
                        self.screen,
                        WALL_COLOR,
                        (x * CELL_SIZE, y * CELL_SIZE + CELL_SIZE),
                        (x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE + CELL_SIZE),
                        wall_thickness,
                    )
                if bits & 8:
                    pygame.draw.line(
                        self.screen,
                        WALL_COLOR,
                        (x * CELL_SIZE, y * CELL_SIZE),
                        (x * CELL_SIZE, y * CELL_SIZE + CELL_SIZE),
                        wall_thickness,
                    )
                if bits & 2:
                    pygame.draw.line(
                        self.screen,
                        WALL_COLOR,
                        (x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE),
                        (x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE + CELL_SIZE),
                        wall_thickness,
                    )

        for x, y in maze.pacgum_positions():
            pygame.draw.circle(
                self.screen,
                PACGUM_COLOR,
                (
                    x * CELL_SIZE + CELL_SIZE // 2,
                    y * CELL_SIZE + CELL_SIZE // 2,
                ),
                2,
            )

        for x, y in maze.super_pacgum_positions():
            pygame.draw.circle(
                self.screen,
                SUPER_COLOR,
                (
                    x * CELL_SIZE + CELL_SIZE // 2,
                    y * CELL_SIZE + CELL_SIZE // 2,
                ),
                6,
            )

        self._draw_pacman()
        for ghost in self.engine.ghosts:
            self._draw_ghost(ghost)
        self._draw_hud()

    def _draw_pacman(self) -> None:
        player = self.engine.player
        cx = player.render_x * CELL_SIZE + CELL_SIZE // 2
        cy = player.render_y * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 2
        direction = player.direction if player.direction else "E"
        base_angle = DIR_ANGLE.get(direction, 0)

        mouth_deg = 20 + 50 * player.mouth_phase
        mouth_rad = math.radians(mouth_deg)

        pygame.draw.circle(self.screen, PLAYER_COLOR,
                           (int(cx), int(cy)), radius)

        start_angle = base_angle - mouth_rad / 2
        end_angle = base_angle + mouth_rad / 2
        factor = 1.2
        p1 = (
            cx + factor * radius * math.cos(start_angle),
            cy + factor * radius * math.sin(start_angle),
        )
        p2 = (
            cx + factor * radius * math.cos(end_angle),
            cy + factor * radius * math.sin(end_angle),
        )
        pygame.draw.polygon(
            self.screen,
            BG_COLOR,
            [(int(cx), int(cy)), (int(p1[0]),
                                  int(p1[1])), (int(p2[0]), int(p2[1]))],
        )

    def _draw_ghost(self, ghost: Ghost) -> None:
        x = ghost.render_x * CELL_SIZE
        y = ghost.render_y * CELL_SIZE
        size = CELL_SIZE - 4
        color = (
            ESCAPE_COLOR
            if ghost.state == ESCAPE
            else GHOST_COLORS.get(ghost.personality, (200, 200, 200))
        )

        rect = pygame.Rect(x + 2, y + 2, size, size - 6)
        pygame.draw.rect(self.screen, color, rect, border_radius=8)

        wave_width = size // 3
        for i in range(3):
            wx = x + 2 + i * wave_width + wave_width // 2
            wy = y + size - 4
            points = []
            for angle in range(0, 181, 10):
                rad = math.radians(angle)
                px = wx + (wave_width // 2) * math.cos(rad)
                py = wy + (wave_width // 2) * math.sin(rad)
                points.append((px, py))
            pygame.draw.polygon(self.screen, color, points)

        eye_radius = 5
        pupil_radius = 2
        for ex, ey in (
            (x + size // 3, y + size // 3),
            (x + 2 * size // 3, y + size // 3),
        ):
            pygame.draw.circle(
                self.screen, (255, 255, 255), (int(ex), int(ey)), eye_radius
            )
            player = self.engine.player
            dx = player.render_x - ghost.render_x
            dy = player.render_y - ghost.render_y
            if dx != 0 or dy != 0:
                dist = math.hypot(dx, dy)
                dx, dy = dx / dist, dy / dist
                px = ex + dx * 2
                py = ey + dy * 2
            else:
                px, py = ex, ey
            pygame.draw.circle(
                self.screen, (0, 0, 255), (int(px), int(py)), pupil_radius
            )

    def _draw_hud(self) -> None:
        hud_y = self.engine.height * CELL_SIZE
        pygame.draw.rect(
            self.screen, (20, 20, 20), (0, hud_y,
                                        self.screen.get_width(), HUD_HEIGHT)
        )
        elapsed = time.time() - self.engine.level_started_at
        remaining = max(0, int(self.engine.level_max_time - elapsed))
        text = self.font.render(
            f"Score: {self.engine.score}   Lives: {self.engine.player.lives}"
            f"Level: {self.engine.current_level}/{self.engine.total_levels}"
            f"Time: {remaining}",
            True,
            TEXT_COLOR,
        )
        self.screen.blit(text, (8, hud_y + 8))

    def _draw_cheat_menu(self) -> None:
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        title = self.big_font.render("CHEAT MENU", True, ACCENT_COLOR)
        title_rect = title.get_rect(center=(self.screen.get_width() // 2, 80))
        self.screen.blit(title, title_rect)

        btn_width = 160
        btn_height = 40
        gap = 12
        cols = 2
        total_width = cols * (btn_width + gap) - gap
        start_x = (self.screen.get_width() - total_width) // 2
        start_y = 150

        for idx, btn in enumerate(self.cheat_defs):
            row = idx // cols
            col = idx % cols
            x = start_x + col * (btn_width + gap)
            y = start_y + row * (btn_height + gap)
            rect = pygame.Rect(x, y, btn_width, btn_height)
            btn["rect"] = rect

            if btn["text"] == "Close":
                color = (80, 80, 80)
            elif btn["toggle"]:
                active = False
                if btn["text"] == "Invincibility":
                    active = self.engine.cheat_invincible
                elif btn["text"] == "Freeze Ghosts":
                    active = self.engine.cheat_ghosts_frozen
                elif btn["text"] == "Speed Boost":
                    active = self.engine.cheat_speed_boost
                color = (0, 200, 0) if active else (60, 60, 120)
            else:
                color = (60, 60, 120)

            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            pygame.draw.rect(self.screen, (200, 200, 200), rect,
                             2, border_radius=8)

            text_surf = self.font.render(btn["text"], True, TEXT_COLOR)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)

        hint = self.small_font.render(
            "Click on a button to toggle or activate", True, TEXT_COLOR
        )
        self.screen.blit(
            hint,
            hint.get_rect(
                center=(
                    self.screen.get_width() // 2,
                    start_y
                    + (len(self.cheat_defs) // cols + 1) * (btn_height + gap)
                    + 20,
                )
            ),
        )
        hint2 = self.small_font.render("Press ESC to close", True, TEXT_COLOR)
        self.screen.blit(
            hint2,
            hint2.get_rect(
                center=(
                    self.screen.get_width() // 2,
                    start_y
                    + (len(self.cheat_defs) // cols + 1) * (btn_height + gap)
                    + 50,
                )
            ),
        )

    def _draw_pause_overlay(self) -> None:
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        lines = ["PAUSED", "P / ENTER: resume", "ESC: main menu"]
        cx, cy = self.screen.get_width() // 2, self.screen.get_height() // 2
        for idx, txt in enumerate(lines):
            font = self.big_font if idx == 0 else self.font
            rendered = font.render(txt, True, TEXT_COLOR)
            self.screen.blit(
                rendered, rendered.get_rect(center=(cx, cy - 20 + idx * 40))
            )

    def _draw_name_entry(self) -> None:
        title = self.big_font.render("Enter your name", True, ACCENT_COLOR)
        self.screen.blit(
            title, title.get_rect(center=(self.screen.get_width() // 2, 80))
        )
        score = self.font.render(f"Final score: {self.engine.score}",
                                 True, TEXT_COLOR)
        self.screen.blit(
            score, score.get_rect(center=(self.screen.get_width() // 2, 130))
        )
        box = self.font.render(self.name_input + "_", True, TEXT_COLOR)
        self.screen.blit(box,
                         box.get_rect(center=(self.screen.get_width() // 2,
                                              170)))

    def _draw_end_screen(self, headline: str) -> None:
        title = self.big_font.render(headline, True, ACCENT_COLOR)
        self.screen.blit(
            title, title.get_rect(center=(self.screen.get_width() // 2, 100))
        )
        prompt = self.font.render("Press ENTER to return", True, TEXT_COLOR)
        self.screen.blit(
            prompt, prompt.get_rect(center=(self.screen.get_width() // 2, 150))
        )


def run_game(config: GameConfig) -> None:
    game = PacmanGame(config)
    game.run()
