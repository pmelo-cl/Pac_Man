"""Persistent, file-robust highscore system.

Scores are stored as a JSON list of ``{"name": str, "score": int}``
objects, sorted descending, capped at :data:`MAX_ENTRIES`. Any file or
format error (missing file, corrupt JSON, wrong types) is handled
silently by falling back to an empty list -- the game must never
crash because of a bad highscore file.
"""

import json
import re
from dataclasses import dataclass
from typing import List

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10
_VALID_NAME_RE = re.compile(r"^[A-Za-z0-9 ]+$")


@dataclass
class HighscoreEntry:
    """A single highscore entry."""

    name: str
    score: int


def sanitize_name(name: str) -> str:
    """Return a safe, truncated, alphanumeric-and-spaces-only player name."""
    cleaned = "".join(ch for ch in name if ch.isalnum() or ch == " ").strip()
    if not cleaned:
        cleaned = "PLAYER"
    return cleaned[:MAX_NAME_LENGTH]


class HighscoreTable:
    """Loads, updates and persists the top highscores to a JSON file."""

    def __init__(self, filename: str) -> None:
        """Load existing highscores from ``filename`` (if any)."""
        self._filename = filename
        self._entries: List[HighscoreEntry] = self._load()

    def _load(self) -> List[HighscoreEntry]:
        try:
            with open(self._filename, "r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

        if not isinstance(raw, list):
            return []

        entries: List[HighscoreEntry] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            name = item.get("name")
            score = item.get("score")
            if not isinstance(name, str) or not _VALID_NAME_RE.match(name):
                continue
            if not isinstance(score,
                              int) or isinstance(score, bool) or score < 0:
                continue
            entries.append(HighscoreEntry(name=name[:MAX_NAME_LENGTH],
                                          score=score))

        entries.sort(key=lambda entry: entry.score, reverse=True)
        return entries[:MAX_ENTRIES]

    def top(self) -> List[HighscoreEntry]:
        """Return the current top entries, best first."""
        return list(self._entries)

    def add(self, name: str, score: int) -> None:
        """Add a new score, re-sort, truncate to the top entries and save."""
        safe_name = sanitize_name(name)
        safe_score = max(0, int(score))
        self._entries.append(HighscoreEntry(name=safe_name, score=safe_score))
        self._entries.sort(key=lambda entry: entry.score, reverse=True)
        self._entries = self._entries[:MAX_ENTRIES]
        self._save()

    def _save(self) -> None:
        payload = [
            {"name": entry.name,
             "score": entry.score} for entry in self._entries
        ]
        try:
            with open(self._filename, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2)
        except OSError:
            pass
