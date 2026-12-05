import json
import os

import streamlit as st


def load_meal_history():
    username = st.session_state.get("username") or "default"
    path = f"data/users/{username}/meal_history.json"
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []
