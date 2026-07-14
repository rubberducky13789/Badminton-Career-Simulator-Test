"""Stable read API used by the game; no restart or module cache is required."""

from __future__ import annotations

from ranking_database import load_players


def load_game_players(category: str | None = None) -> dict:
    database = load_players()
    players = database["players"]
    if category:
        players = [player for player in players if player.get("category") == category]
    return {**database, "players": players}
