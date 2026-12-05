import json
import os
from datetime import date, timedelta

import streamlit as st


def get_stats_file():
    username = st.session_state.get("username") or "default"
    user_dir = f"data/users/{username}"
    os.makedirs(user_dir, exist_ok=True)
    return f"{user_dir}/stats.json"


def load_stats():
    stats_file = get_stats_file()
    stats = {"streak": 0, "total_workouts": 0, "last_workout_date": None}
    if os.path.exists(stats_file):
        try:
            with open(stats_file, "r") as f:
                stats.update(json.load(f))
        except (json.JSONDecodeError, OSError):
            pass
    return stats


def update_stats():
    """Count a finished workout. The streak counts consecutive days, not sessions."""
    stats = load_stats()
    today = date.today()
    last = stats.get("last_workout_date")
    last = date.fromisoformat(last) if last else None

    if last == today:
        pass  # second workout today: streak unchanged
    elif last == today - timedelta(days=1):
        stats["streak"] += 1
    else:
        stats["streak"] = 1

    stats["total_workouts"] += 1
    stats["last_workout_date"] = today.isoformat()

    with open(get_stats_file(), "w") as f:
        json.dump(stats, f, indent=4)
