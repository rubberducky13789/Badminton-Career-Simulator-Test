"""Orchestrate scraping, comparison, and safe database replacement."""

from __future__ import annotations

from ranking_database import load_players, save_changes, save_players, timestamp


def player_key(player: dict) -> str:
    """Prefer AiScore's stable profile URL so category moves remain one change."""
    return (player.get("profile") or player.get("name", "")).casefold().strip()


def compare_rankings(old_players: list[dict], new_players: list[dict], detected_at: str) -> list[dict]:
    old_by_key = {player_key(player): player for player in old_players}
    new_by_key = {player_key(player): player for player in new_players}
    changes = []
    for key in sorted(old_by_key.keys() | new_by_key.keys()):
        old = old_by_key.get(key)
        new = new_by_key.get(key)
        if old is None:
            change_type = "added"
        elif new is None:
            change_type = "removed"
        elif any(old.get(field) != new.get(field) for field in ("world_rank", "points", "country", "category")):
            change_type = "changed"
        else:
            continue
        current = new or old or {}
        changes.append({
            "player_name": current.get("name", ""), "category": current.get("category", ""),
            "change_type": change_type, "old_rank": old.get("world_rank") if old else None,
            "new_rank": new.get("world_rank") if new else None,
            "old_points": old.get("points") if old else None, "new_points": new.get("points") if new else None,
            "old_country": old.get("country") if old else None, "new_country": new.get("country") if new else None,
            "detected_at": detected_at,
        })
    return changes


def update_rankings(show_browser: bool = False) -> dict:
    # Keep Playwright optional until the user actually requests a refresh, so
    # the game can still start and use its last JSON snapshot offline.
    from ranking_scraper import scrape_all

    old_database = load_players()
    new_players = scrape_all(show_browser=show_browser)
    completed_at = timestamp()
    changes = compare_rankings(old_database["players"], new_players, completed_at)
    database = save_players(new_players, completed_at)
    save_changes(changes, completed_at)
    return {"database": database, "changes": changes, "change_count": len(changes)}
