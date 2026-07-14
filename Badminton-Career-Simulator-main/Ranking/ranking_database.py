"""Atomic JSON persistence for the game-facing ranking database."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PLAYERS_FILE = ROOT / "players_rankings.json"
CHANGES_FILE = ROOT / "ranking_changes.json"
SOURCE = "AiScore BWF Rankings"


def timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def empty_database() -> dict:
    return {"last_updated": None, "source": SOURCE, "players": []}


def read_json(path: Path, default: dict) -> dict:
    try:
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else default
    except (OSError, ValueError, json.JSONDecodeError):
        return default


def load_players() -> dict:
    data = read_json(PLAYERS_FILE, empty_database())
    if not isinstance(data.get("players"), list):
        return empty_database()
    return {**empty_database(), **data}


def load_changes() -> dict:
    data = read_json(CHANGES_FILE, {"last_updated": None, "changes": []})
    return data if isinstance(data.get("changes"), list) else {"last_updated": None, "changes": []}


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f"{path.stem}-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def save_players(players: list[dict], updated_at: str | None = None) -> dict:
    database = {"last_updated": updated_at or timestamp(), "source": SOURCE, "players": players}
    atomic_write(PLAYERS_FILE, database)
    return database


def save_changes(changes: list[dict], updated_at: str | None = None) -> dict:
    report = {"last_updated": updated_at or timestamp(), "changes": changes}
    atomic_write(CHANGES_FILE, report)
    return report
