"""Local web interface for browsing and updating BWF rankings."""

from __future__ import annotations

import threading

from flask import Flask, jsonify, render_template, request

from lookup_aiscore_ranking import normalize_name
from game_player_loader import load_game_players
from ranking_updater import update_rankings as run_ranking_update


app = Flask(__name__)
update_lock = threading.Lock()


def filter_rankings(
    rows: list[dict[str, str]], query: str = "", category: str = ""
) -> list[dict[str, str]]:
    query_tokens = set(normalize_name(query).split())
    filtered = []
    for row in rows:
        if category and row.get("category") != category:
            continue
        name_tokens = set(normalize_name(row.get("name", "")).split())
        if query_tokens and not query_tokens.issubset(name_tokens):
            continue
        filtered.append(row)
    return filtered


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/rankings")
def rankings():
    rows = load_game_players()["players"]
    rows = filter_rankings(
        rows,
        query=request.args.get("query", ""),
        category=request.args.get("category", ""),
    )
    # Preserve the browser's original display contract while JSON uses explicit names.
    displayed = [{**row, "rank": row.get("world_rank")} for row in rows]
    return jsonify({"rankings": displayed, "count": len(displayed)})


@app.post("/api/update")
def update_rankings():
    if not update_lock.acquire(blocking=False):
        return jsonify({"error": "A ranking update is already running."}), 409

    try:
        try:
            result = run_ranking_update()
        except Exception as error:
            return jsonify({"error": f"Ranking update failed: {error}"}), 502
        database = result["database"]
        return jsonify(
            {
                "message": "Rankings updated successfully.",
                "completed_at": database["last_updated"],
                "changes": result["change_count"],
                "ranking_count": len(database["players"]),
            }
        )
    finally:
        update_lock.release()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
