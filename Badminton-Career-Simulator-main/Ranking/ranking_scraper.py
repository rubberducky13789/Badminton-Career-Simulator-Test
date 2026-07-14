"""Retrieve and normalize every AiScore BWF ranking category."""

from __future__ import annotations

import re

from playwright.sync_api import sync_playwright

from lookup_aiscore_ranking import RANKING_CATEGORIES, read_rankings


USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"


def integer(value) -> int | None:
    digits = re.sub(r"[^0-9]", "", str(value or ""))
    return int(digits) if digits else None


def normalize_player(row: dict, category: str) -> dict:
    return {
        "name": row.get("name", "").strip(),
        "country": row.get("country", "").strip(),
        "category": category,
        "world_rank": integer(row.get("rank")),
        "points": integer(row.get("points")),
        "movement": row.get("movement", "").strip(),
        "profile": row.get("profile", "").strip(),
        # Game-specific fields can be added here later without changing storage code.
        "stats": {},
        "match_history": [],
        "game_ratings": {},
        "tournament_results": [],
        "ai_difficulty": None,
    }


def scrape_all(show_browser: bool = False) -> list[dict]:
    players = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=not show_browser)
        try:
            page = browser.new_page(user_agent=USER_AGENT)
            for _, (category, url) in RANKING_CATEGORIES.items():
                rows = read_rankings(page, url)
                players.extend(normalize_player(row, category) for row in rows)
        finally:
            browser.close()
    if not players:
        raise RuntimeError("AiScore returned no ranking rows.")
    return players
