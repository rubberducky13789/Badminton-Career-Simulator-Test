"""Export all current AiScore BWF rankings to the shared JSON database."""

from __future__ import annotations

import argparse
import sys
from ranking_database import save_players


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export all five current AiScore BWF rankings to players_rankings.json."
    )
    parser.add_argument(
        "--show-browser",
        action="store_true",
        help="Show Chrome while loading the rankings page",
    )
    args = parser.parse_args()

    try:
        from ranking_scraper import scrape_all
        rankings = scrape_all(show_browser=args.show_browser)
    except Exception as error:
        print(f"Ranking export failed: {error}", file=sys.stderr)
        return 1

    database = save_players(rankings)
    print(f"Stored {len(database['players'])} players in players_rankings.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
