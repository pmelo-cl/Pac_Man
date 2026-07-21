*This project has been created as part of the 42 curriculum by pmelo-cl and vhedo-ga.*

# Pac-Man

## Description

A complete, playable recreation of the classic 1980 Pac-Man arcade game in
Python. The player moves through a procedurally generated maze, eats
pacgums and super-pacgums, and must avoid (or, temporarily, hunt) four
ghosts — each with its own chase personality — across at least 10 levels.

The project is split into a pure, graphics-independent game engine
(`game/engine.py`, `game/maze.py`, `game/player.py`, `game/ghost.py`,
`game/config_loader.py`, `game/highscore.py`) and a Pygame presentation
layer (`game/ui.py`). This separation keeps the logic unit-testable
without a display.

## Instructions

### Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) for dependency management (or any
  other tool of your choice — `pip`, `pipx`, etc.)

### Install

```sh
make install
```

This resolves and installs `pygame` plus the assigned `mazegenerator`
package (vendored, unmodified, under `third_party/mazegenerator/` and
installed as a local path dependency).

### Run

```sh
make run
# or, with a custom config:
make run CONFIG=my_config.json
# equivalent to:
uv run python3 pac-man.py config.json
```

### Controls

- Arrow keys or WASD: move
- `P` or `Esc`: pause / resume
- `F1`: toggle invincibility (cheat)
- `F2`: freeze ghosts (cheat)
- `F3`: skip the current level (cheat)
- `F4`: add an extra life (cheat)
- `F5`: toggle player speed boost (cheat)

### Debug

```sh
make debug
```

Runs the game under Python's built-in `pdb` debugger.

### Lint

```sh
make lint          # flake8 + mypy (mandatory flags)
make lint-strict    # flake8 + mypy --strict
```

### Tests

```sh
make test
```

Runs the (non-graded) pytest suite under `tests/`.

### Package

```sh
make package
```

Builds a standalone executable with PyInstaller (`dist/pacman`). This is
the packaging script referenced in the project packaging chapter; the
actual upload to a store front (Steam/Itch.io) is a manual, one-time
step performed outside of this repository once the executable is built.

### Clean

```sh
make clean
```

The page of itch.io where you can download the executable is https://victorrrrrr123.itch.io/42-pacman

## Configuration

The game is launched with exactly one argument: a path to a JSON
configuration file (comments starting with `#` or `//`, and `/* */`
block comments, are stripped before parsing). Any missing, invalid, or
unknown key falls back to a safe default and prints a warning — the
game never crashes because of a bad config file.

| Key | Default | Description |
|---|---|---|
| `highscore_filename` | `"highscores.json"` | Where highscores are persisted |
| `levels` | one 21x21 level, seed 42 | Array of `{width, height, seed}` per level; a seed of `0` means random |
| `total_levels` | `10` | Number of levels to complete for victory |
| `lives` | `3` | Player starting lives |
| `ghost_count` | `4` | Number of ghosts (capped at 4, one per corner) |
| `points_per_pacgum` | `10` | Score per pacgum |
| `points_per_super_pacgum` | `50` | Score per super-pacgum |
| `points_per_ghost` | `200` | Score per eaten ghost |
| `level_max_time` | `90` | Seconds allowed per level before a life is lost |
| `powerup_duration` | `7.0` | Seconds ghosts stay edible after a super-pacgum |
| `respawn_delay` | `5.0` | Seconds before an eaten ghost respawns |

See `config.json` at the repository root for a working example.

## Highscore system

Highscores are stored as a JSON list of `{"name": str, "score": int}`
objects in the file named by `highscore_filename` (default
`highscores.json`, gitignored). The table is loaded at startup and saved
after every new entry. Player names are sanitized to at most 10
alphanumeric-and-space characters; scores are clamped to non-negative
integers. Any file or format error (missing file, corrupt JSON, wrong
types) is handled silently by falling back to an empty table rather than
crashing. The top 10 scores are kept and shown on the main menu; the
player is prompted to enter a name whenever a game ends (win or lose).

This approach (plain JSON on disk) was chosen for simplicity and easy
inspection/portability, matching the scope of the project.

## Maze Generation

Level layouts are produced by the assigned third-party `mazegenerator`
package (v2.0.2), vendored unmodified under `third_party/mazegenerator/`
and installed as a local dependency via `uv`. `game/maze.py` is a thin
adapter: it calls `MazeGenerator(size=(w, h), perfect=False, seed=seed)`
(imperfect mazes are required for Pac-Man-style corridors with loops),
reads the resulting 2D wall-bitmask grid, and layers pacgum/super-pacgum
placement and BFS pathfinding on top — without altering the generator
itself. If the generator raises, `Maze.__init__` wraps and re-raises a
clear `RuntimeError`, which the engine's config/CLI error handling turns
into a clean message instead of a traceback.

## Implementation

- **Engine** (`game/engine.py`): owns the maze, player, and ghost list;
  resolves player movement, ghost AI ticks, pacgum/ghost collisions,
  scoring, level timing/progression, and cheat toggles. Entirely
  Pygame-free so it can run (and be tested) headlessly.
- **Ghosts** (`game/ghost.py`): four personalities —
  `BLINKY` (direct chase), `PINKY` (ambushes 4 tiles ahead of the
  player's facing direction), `INKY` (targets a point mirrored through
  Blinky's position, for unpredictable movement), `CLYDE` (chases from
  afar but flees to its home corner once within 8 tiles). All fall back
  to direct chase when extra context is missing, and all flee to the
  farthest corner when edible (`ESCAPE`) and return home when eaten
  (`RESPAWN`).
- **Configuration** (`game/config_loader.py`): comment-stripping JSON
  loader with per-field validation and defaults; never raises.
- **Highscore** (`game/highscore.py`): validated, persistent JSON table.
- **UI** (`game/ui.py`): Pygame state machine — main menu (with
  highscores), instructions, in-game HUD, pause menu, name entry, and
  game-over/victory screens.

## General Software Architecture

```
pac-man.py            CLI entry point: arg parsing, config loading, error handling
game/
  config_loader.py     JSON+comments config parsing & validation -> GameConfig
  highscore.py         HighscoreTable: load/add/persist top-10 scores
  maze.py              Maze: adapts MazeGenerator, pacgums, BFS pathfinding
  player.py            Player: position, lives, power-up state
  ghost.py             Ghost: state machine (CHASE/ESCAPE/RESPAWN) + 4 personalities
  engine.py            GameEngine: ties everything together, one update() per tick
  ui.py                PacmanGame: Pygame window, state machine, rendering, input
third_party/
  mazegenerator/       Assigned A-Maze-ing package (vendored, unmodified)
tests/                 pytest unit tests for maze/player/ghost/engine (not graded)
```

`GameEngine` depends only on `Maze`, `Player`, and `Ghost` (plus a
`GameConfig`); `PacmanGame` (in `ui.py`) depends only on `GameEngine`,
`GameConfig`, and `HighscoreTable`. This one-directional dependency
graph is what keeps the logic layer testable without a display.

## Project Management

This project was planned and tracked using a simple Kanban board with
three columns (To Do / In Progress / Done), covering the mandatory
scope: config loading, maze integration, player/ghost logic, cheat
mode, highscore persistence, and the Pygame UI. See
[`project-management/`](./project-management/) for the timeline,
progress tracking notes, risk analysis, and acceptance test plan.

## Resources

- [Pac-Man (Wikipedia)](https://en.wikipedia.org/wiki/Pac-Man) — history
  and original ghost AI behavior that inspired the four personalities.
- [Pygame documentation](https://www.pygame.org/docs/) — event loop,
  drawing primitives, and font rendering used throughout `game/ui.py`.
- [uv documentation](https://docs.astral.sh/uv/) — dependency
  management and local path dependencies (used for the vendored
  `mazegenerator` package).
- Python standard library docs for `json`, `dataclasses`, `collections.deque`
  (BFS queue), and `unittest`/`pytest`.

**How AI was used**: an AI assistant (Claude) was used to review and
refactor the initial engine/maze/player/ghost modules (translating
inline comments to English docstrings, adding type hints), to design
and implement the ghost personality system (`BLINKY`/`PINKY`/`INKY`/
`CLYDE`), the configuration loader with comment-stripping and per-field
validation, the JSON highscore persistence layer, the Pygame UI state
machine, the Makefile/`pyproject.toml` project setup with `uv`, and the
pytest test suite. All generated code was read, run, lint-checked
(`flake8`, `mypy --strict`) and tested locally before being kept.