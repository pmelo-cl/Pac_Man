#!/usr/bin/env python3
"""Command-line entry point for the Pac-Man game.

Usage:
    python3 pac-man.py config.json

Exactly one argument is required: the path to a JSON configuration
file (comments starting with ``#`` or ``//`` are supported). Any
error is reported with a clear message; this script never lets a
Python traceback reach the user.
"""

from pathlib import Path
import sys

from game.config_loader import load_config


def resource_path(filename: str) -> Path:
    """Return the path to an embedded resource."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS")) / filename
    return Path(__file__).parent / filename


def main(argv: list[str]) -> int:
    """Parse arguments, load configuration and start the game.

    Returns:
        A process exit code (0 on success, 1 on usage or fatal error).
    """

    if len(argv) == 2:
        config_path = Path(argv[1])
    elif len(argv) == 1:
        config_path = resource_path("config.json")
    else:
        print("Usage: pacman [config.json]", file=sys.stderr)
        return 1

    config = load_config(str(config_path))
    for warning in config.warnings:
        print(f"[config] {warning}")

    try:
        from game.ui import run_game
    except ImportError as exc:
        print(
            f"Error: could not start the graphical interface ({exc}).",
            file=sys.stderr
        )
        print("Make sure dependencies are installed: make install",
              file=sys.stderr
              )
        return 1

    try:
        run_game(config)
    except Exception as exc:
        print(f"Fatal error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
