import json
import os
import streamlit as st
from datetime import datetime

def get_workout_history_file():
    """Returns the user-isolated workout history path."""
    username = st.session_state.get("username", "default")
    user_dir = f"data/users/{username}"
    os.makedirs(user_dir, exist_ok=True)
    return f"{user_dir}/workout_history.json"

def save_workout(workout_data, active_index=0):
    """Saves temporary or active workout layout parameters."""
    pass

def save_completed_workout(workout_log, calories_burned):
    """Appends a freshly completed workout entry to user profile log."""
    history_file = get_workout_history_file()
    history = load_completed_workouts()
    
    # Calculate duration safely based on total exercise times
    total_time_sec = sum(int(ex.get("time", 0)) for ex in workout_log)
    duration_min = max(1, total_time_sec // 60)
            
    log_entry = {
        "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_calories": calories_burned,
        "duration": duration_min,
        "exercise_count": len(workout_log),
        "goal": st.session_state.get("workout_goal", "General Fitness"),
        "workout": workout_log
    }
    history.append(log_entry)
    
    with open(history_file, "w") as f:
        json.dump(history, f, indent=4)

def load_completed_workouts():
    """Loads all logs saved inside the individual user's history file."""
    history_file = get_workout_history_file()
    if os.path.exists(history_file):
        try:
            with open(history_file, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def delete_completed_workout(index):
    """Deletes a specific entry index from the current user's file profile logs."""
    history_file = get_workout_history_file()
    history = load_completed_workouts()
    if 0 <= index < len(history):
        history.pop(index)
        with open(history_file, "w") as f:
            json.dump(history, f, indent=4)

def delete_all_completed_workouts():
    """Clears out the entire workout history file for the active user profile."""
    history_file = get_workout_history_file()
    if os.path.exists(history_file):
        with open(history_file, "w") as f:
            json.dump([], f, indent=4)