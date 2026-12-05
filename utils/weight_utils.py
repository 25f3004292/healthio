import json
import os

import streamlit as st


def _weight_file():
    username = st.session_state.get("username") or "default"
    os.makedirs(f"data/users/{username}", exist_ok=True)
    return f"data/users/{username}/weight_history.json"


def load_weight_history():
    path = _weight_file()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_weight_entry(entry):
    history = load_weight_history()
    history.append(entry)
    with open(_weight_file(), "w") as f:
        json.dump(history, f, indent=4)
