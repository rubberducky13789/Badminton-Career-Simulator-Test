"""Command-line wrapper for the JSON ranking update pipeline."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))
from ranking_updater import update_rankings


def main() -> int:
    try:
        result = update_rankings()
    except Exception as error:
        print(f"Ranking update failed: {error}", file=sys.stderr)
        return 1
    print(f"Stored {len(result['database']['players'])} players in players_rankings.json.")
    print(f"Detected {result['change_count']} ranking changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
