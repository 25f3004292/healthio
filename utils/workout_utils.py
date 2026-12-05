import json
import os

from datetime import datetime

import streamlit as st

# ---------------- FILE PATHS (per user) ----------------

def _user_dir():
    username = st.session_state.get("username") or "default"
    path = f"data/users/{username}"
    os.makedirs(path, exist_ok=True)
    return path


def _history_file():
    return f"{_user_dir()}/workout_history.json"


def _completed_file():
    return f"{_user_dir()}/completed_workouts.json"


# ---------------- SAVE GENERATED WORKOUT ----------------

def save_workout(workout, calories):

    data = {
        "time": str(datetime.now()),
        "calories": calories,
        "workout": workout
    }

    try:
        with open(_history_file(), "r") as f:
            history = json.load(f)
    except:
        history = []

    history.append(data)

    with open(_history_file(), "w") as f:
        json.dump(history, f, indent=4)


# ---------------- SAVE COMPLETED WORKOUT ----------------

def save_completed_workout(workout, calories, duration=0, goal="Workout"):

    data = {
        "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "goal": goal,
        "duration": duration,
        "total_calories": calories,
        "exercise_count": len(workout),
        "workout": workout
    }

    try:
        with open(_completed_file(), "r") as f:
            history = json.load(f)
    except:
        history = []

    history.append(data)

    with open(_completed_file(), "w") as f:
        json.dump(history, f, indent=4)


# ---------------- LOAD COMPLETED WORKOUTS ----------------

def load_completed_workouts():

    if not os.path.exists(_completed_file()):
        return []

    try:
        with open(_completed_file(), "r") as f:
            return json.load(f)
    except:
        return []


# ---------------- DELETE SINGLE WORKOUT ----------------

def delete_completed_workout(index):
    """index = global position in the flat completed_workouts list"""

    workouts = load_completed_workouts()

    if 0 <= index < len(workouts):
        workouts.pop(index)

    with open(_completed_file(), "w") as f:
        json.dump(workouts, f, indent=4)


# ---------------- DELETE ALL WORKOUTS ----------------

def delete_all_completed_workouts():

    with open(_completed_file(), "w") as f:
        json.dump([], f, indent=4)