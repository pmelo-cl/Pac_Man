"""
Robust configuration loader.

The configuration file is JSON, extended to accept ``#`` and ``//``
line comments and ``/* ... */`` block comments (stripped before
parsing). Any missing, invalid or unknown key is handled gracefully:
missing/invalid values fall back to safe defaults and a message is
logged; unknown keys are ignored. This module never raises on bad
input -- callers always get back a valid, usable configuration.
"""

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List

DEFAULT_HIGHSCORE_FILENAME = "highscores.json"
DEFAULT_MAZE_WIDTH = 21
DEFAULT_MAZE_HEIGHT = 21
DEFAULT_LIVES = 3
DEFAULT_POINTS_PER_PACGUM = 10
DEFAULT_POINTS_PER_SUPER_PACGUM = 50
DEFAULT_POINTS_PER_GHOST = 200
DEFAULT_SEED = 42
DEFAULT_LEVEL_MAX_TIME = 90.0
DEFAULT_GHOST_COUNT = 4
DEFAULT_POWERUP_DURATION = 7.0
DEFAULT_RESPAWN_DELAY = 5.0
DEFAULT_TOTAL_LEVELS = 10

_COMMENT_LINE_RE = re.compile(r"^\s*(#|//)")
_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


@dataclass
class LevelConfig:
    """Per-level maze parameters."""

    width: int = DEFAULT_MAZE_WIDTH
    height: int = DEFAULT_MAZE_HEIGHT
    seed: int = DEFAULT_SEED


@dataclass
class GameConfig:
    """Fully validated, ready-to-use game configuration."""

    highscore_filename: str = DEFAULT_HIGHSCORE_FILENAME
    levels: List[LevelConfig] = field(default_factory=lambda: [LevelConfig()])
    lives: int = DEFAULT_LIVES
    points_per_pacgum: int = DEFAULT_POINTS_PER_PACGUM
    points_per_super_pacgum: int = DEFAULT_POINTS_PER_SUPER_PACGUM
    points_per_ghost: int = DEFAULT_POINTS_PER_GHOST
    level_max_time: float = DEFAULT_LEVEL_MAX_TIME
    ghost_count: int = DEFAULT_GHOST_COUNT
    powerup_duration: float = DEFAULT_POWERUP_DURATION
    respawn_delay: float = DEFAULT_RESPAWN_DELAY
    total_levels: int = DEFAULT_TOTAL_LEVELS
    warnings: List[str] = field(default_factory=list)


def _strip_comments(raw_text: str) -> str:
    """Remove ``#``/``//`` line comments and ``/* */`` block comments."""
    without_blocks = _BLOCK_COMMENT_RE.sub("", raw_text)
    kept_lines = [
        line
        for line in without_blocks.splitlines()
        if not _COMMENT_LINE_RE.match(line)
    ]
    return "\n".join(kept_lines)


def _positive_int(value: Any, default: int, warnings: List[str],
                  name: str) -> int:
    try:
        result = int(value)
        if result <= 0:
            raise ValueError
        return result
    except (TypeError, ValueError):
        warnings.append(
            f"Invalid value for '{name}', using default {default}."
        )
        return default


def _non_negative_number(
    value: Any, default: float, warnings: List[str], name: str
) -> float:
    try:
        result = float(value)
        if result < 0:
            raise ValueError
        return result
    except (TypeError, ValueError):
        warnings.append(
            f"Invalid value for '{name}', using default {default}."
        )
        return default


def _parse_levels(raw_levels: Any, warnings: List[str]) -> List[LevelConfig]:
    if not isinstance(raw_levels, list) or not raw_levels:
        return [LevelConfig()]

    levels: List[LevelConfig] = []
    for index, entry in enumerate(raw_levels):
        if not isinstance(entry, dict):
            warnings.append(
                f"Level entry {index} is not an object, using defaults."
            )
            levels.append(LevelConfig())
            continue
        width = _positive_int(
            entry.get("width", DEFAULT_MAZE_WIDTH),
            DEFAULT_MAZE_WIDTH,
            warnings,
            f"levels[{index}].width",
        )
        height = _positive_int(
            entry.get("height", DEFAULT_MAZE_HEIGHT),
            DEFAULT_MAZE_HEIGHT,
            warnings,
            f"levels[{index}].height",
        )
        raw_seed = entry.get("seed")
        seed = (
            _positive_int(
                raw_seed,
                DEFAULT_SEED,
                warnings,
                f"levels[{index}].seed",
            )
            if raw_seed
            else 0
        )
        levels.append(LevelConfig(width=width, height=height, seed=seed))
    return levels


def load_config(path: str) -> GameConfig:
    """Load and validate a configuration file, never raising on bad input.

    Args:
        path: Path to the JSON configuration file.

    Returns:
        A :class:`GameConfig` populated from the file, with any missing
        or invalid field replaced by a safe default. ``warnings``
        contains a human-readable trail of every substitution made.
    """
    warnings: List[str] = []
    raw: Dict[str, Any] = {}

    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw_text = handle.read()
        cleaned = _strip_comments(raw_text)
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            raw = parsed
        else:
            warnings.append(
                "Configuration root is not a JSON object, "
                "using all defaults."
            )
    except FileNotFoundError:
        warnings.append(
            f"Configuration file '{path}' not found, using all defaults."
        )
    except json.JSONDecodeError as exc:
        warnings.append(
            f"Configuration file is not valid JSON ({exc}), "
            "using all defaults."
        )
    except OSError as exc:
        warnings.append(
            f"Could not read configuration file ({exc}), "
            "using all defaults."
        )

    highscore_filename = raw.get("highscore_filename",
                                 DEFAULT_HIGHSCORE_FILENAME)
    if not isinstance(highscore_filename,
                      str) or not highscore_filename.strip():
        warnings.append("Invalid 'highscore_filename', using default.")
        highscore_filename = DEFAULT_HIGHSCORE_FILENAME

    config = GameConfig(
        highscore_filename=highscore_filename,
        levels=_parse_levels(raw.get("levels"), warnings),
        lives=_positive_int(
            raw.get("lives", DEFAULT_LIVES),
            DEFAULT_LIVES,
            warnings,
            "lives",
        ),
        points_per_pacgum=_positive_int(
            raw.get("points_per_pacgum", DEFAULT_POINTS_PER_PACGUM),
            DEFAULT_POINTS_PER_PACGUM,
            warnings,
            "points_per_pacgum",
        ),
        points_per_super_pacgum=_positive_int(
            raw.get(
                "points_per_super_pacgum",
                DEFAULT_POINTS_PER_SUPER_PACGUM,
            ),
            DEFAULT_POINTS_PER_SUPER_PACGUM,
            warnings,
            "points_per_super_pacgum",
        ),
        points_per_ghost=_positive_int(
            raw.get("points_per_ghost", DEFAULT_POINTS_PER_GHOST),
            DEFAULT_POINTS_PER_GHOST,
            warnings,
            "points_per_ghost",
        ),
        level_max_time=_non_negative_number(
            raw.get("level_max_time", DEFAULT_LEVEL_MAX_TIME),
            DEFAULT_LEVEL_MAX_TIME,
            warnings,
            "level_max_time",
        ),
        ghost_count=_positive_int(
            raw.get("ghost_count", DEFAULT_GHOST_COUNT),
            DEFAULT_GHOST_COUNT,
            warnings,
            "ghost_count",
        ),
        powerup_duration=_non_negative_number(
            raw.get("powerup_duration", DEFAULT_POWERUP_DURATION),
            DEFAULT_POWERUP_DURATION,
            warnings,
            "powerup_duration",
        ),
        respawn_delay=_non_negative_number(
            raw.get("respawn_delay", DEFAULT_RESPAWN_DELAY),
            DEFAULT_RESPAWN_DELAY,
            warnings,
            "respawn_delay",
        ),
        total_levels=_positive_int(
            raw.get("total_levels", DEFAULT_TOTAL_LEVELS),
            DEFAULT_TOTAL_LEVELS,
            warnings,
            "total_levels",
        ),
        warnings=warnings,
    )

    if config.ghost_count > 4:
        warnings.append("'ghost_count' capped at 4 (one per maze corner).")
        config.ghost_count = 4

    for key in list(raw.keys()):
        if key not in {
            "highscore_filename",
            "levels",
            "lives",
            "points_per_pacgum",
            "points_per_super_pacgum",
            "points_per_ghost",
            "level_max_time",
            "ghost_count",
            "powerup_duration",
            "respawn_delay",
            "total_levels",
        }:
            warnings.append(
                f"Unknown configuration key '{key}' ignored."
            )

    return config
