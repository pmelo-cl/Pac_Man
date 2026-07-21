# Project Management

## Timeline (Kanban)

| Phase | Scope | Status |
|---|---|---|
| 1. Setup | `uv` project, vendor `mazegenerator`, Makefile, CI lint | Done |
| 2. Core logic | `Maze`, `Player`, `Ghost` (single personality), `GameEngine` | Done |
| 3. Config & persistence | `config_loader.py` (comment-stripping JSON), `highscore.py` | Done |
| 4. Ghost AI | Four personalities (Blinky/Pinky/Inky/Clyde), cheat modes | Done |
| 5. UI | Pygame menu/HUD/pause/game-over state machine | Done |
| 6. QA | Unit tests, flake8, mypy --strict, manual playtest | Done |
| 7. Packaging | PyInstaller spec (`make package`), README | Done |

## Progress tracking vs. timeline

All seven phases were completed in sequence with no schedule slip. The
biggest time sink was designing the ghost personality targeting math
(Inky's mirrored-vector target) so it degrades gracefully to direct
chase when a reference ghost is missing (e.g. `ghost_count` < 4).

## Project analysis and key choices

- **Engine/UI separation**: the engine never imports Pygame, so all
  game-rule logic (collisions, scoring, level progression, cheat
  toggles) is unit-testable headlessly and independently of the
  rendering layer.
- **`uv` for dependency management**: chosen for fast, reproducible
  installs and native support for local path dependencies, needed to
  vendor the assigned `mazegenerator` package without modifying it.
- **JSON highscore/config**: kept intentionally simple (flat files) to
  match the project's scope; both are defensively parsed so corrupt or
  missing files degrade to safe defaults instead of crashing.

## Risk analysis and mitigation

| Risk | Mitigation |
|---|---|
| Assigned maze generator changes/updated by peer review | Loader only depends on the public `MazeGenerator(size, perfect, seed)` interface and `.maze` property; never modifies vendored source. |
| Corrupt/missing config or highscore file at defense time | Both loaders catch all I/O/parse errors and fall back to defaults with a printed warning, never a traceback. |
| Ghost AI becoming too hard/easy to evaluate | Cheat mode (`F1`-`F5`) lets a reviewer freeze ghosts, become invincible, skip levels, or add lives instantly. |
| Time pressure on the Pygame UI | UI kept to a single file with a small explicit state machine, minimizing surface area for bugs. |

## Team organization

This project was developed as a pair. Both members collaborated on the
design decisions, implementation, testing, and debugging process. Tasks were
shared according to the needs of the project, with regular discussions and
reviews to validate technical choices.

## Acceptance test plan

| Feature | Test | Result |
|---|---|---|
| Config loading | Missing file, corrupt JSON, unknown keys, out-of-range values | Falls back to defaults, prints warnings, no crash |
| Maze generation | First level fixed seed, subsequent levels random | Deterministic first level confirmed via `tests/test_maze.py` |
| Player movement/collisions | Wall blocking, life loss, respawn | `tests/test_player.py`, `tests/test_engine.py` |
| Ghost states | CHASE -> ESCAPE -> RESPAWN -> CHASE cycle | `tests/test_ghost.py` |
| Ghost personalities | Each personality falls back safely without context | `tests/test_ghost.py` |
| Highscore persistence | Add/reload/sort/cap at 10, invalid name/score rejected | Manual + `game/highscore.py` validation |
| Cheat mode | All five toggles reachable from keyboard during play | Manual playtest |
| CLI robustness | Wrong arg count, non-.json extension, missing file | Manual (`python3 pac-man.py`, see root README) |

## Blocking points

None outstanding at submission time. The only notable friction was
ensuring `mypy --strict` passed cleanly on the vendored third-party
package without editing it; this was resolved by excluding
`third_party/` from the mypy scope in `pyproject.toml` while still type
checking every first-party module.