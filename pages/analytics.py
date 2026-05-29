import streamlit as st
import json
import os
from datetime import datetime, timedelta

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="Workout Analytics",
    page_icon="📊",
    layout="wide"
)

# -------------------------
# DATA FILE
# -------------------------
DATA_FILE = "data/completed_workouts.json"

# -------------------------
# LOAD WORKOUTS
# -------------------------
def load_completed_workouts():

    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)

            if isinstance(data, list):
                return data

            return []

    except:
        return []

workouts = load_completed_workouts()

# -------------------------
# TITLE
# -------------------------
st.title("📊 Workout Analytics Dashboard")

if not workouts:
    st.warning("No completed workouts found.")
    st.stop()

# -------------------------
# HELPER FUNCTION
# -------------------------
def parse_date(date_str):

    if not date_str:
        return None

    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

# -------------------------
# TOTAL WORKOUTS
# -------------------------
total_workouts = len(workouts)

# -------------------------
# TOTAL CALORIES
# -------------------------
total_calories = sum(
    workout.get("total_calories", 0)
    for workout in workouts
)

# -------------------------
# TOTAL MINUTES
# -------------------------
total_minutes = sum(
    workout.get("total_minutes", 0)
    for workout in workouts
)

# -------------------------
# WEEKLY WORKOUTS
# -------------------------
last_7_days = datetime.now() - timedelta(days=7)

weekly_workouts = 0

for workout in workouts:

    workout_date = parse_date(
        workout.get("date")
    )

    if workout_date and workout_date >= last_7_days:
        weekly_workouts += 1

# -------------------------
# STREAK FUNCTION
# -------------------------
def calculate_streak(workouts):

    valid_dates = []

    for workout in workouts:

        workout_date = parse_date(
            workout.get("date")
        )

        if workout_date:
            valid_dates.append(
                workout_date.date()
            )

    if not valid_dates:
        return 0

    # Remove duplicates + sort descending
    unique_dates = sorted(
        list(set(valid_dates)),
        reverse=True
    )

    streak = 0
    current_day = datetime.now().date()

    for date in unique_dates:

        if date == current_day:
            streak += 1
            current_day -= timedelta(days=1)

        elif date == current_day - timedelta(days=1):
            streak += 1
            current_day = date - timedelta(days=1)

        else:
            break

    return streak

current_streak = calculate_streak(workouts)

# -------------------------
# METRICS
# -------------------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "🏋 Total Workouts",
        total_workouts
    )

with col2:
    st.metric(
        "🔥 Calories Burned",
        f"{total_calories} kcal"
    )

with col3:
    st.metric(
        "📅 Weekly Workouts",
        weekly_workouts
    )

with col4:
    st.metric(
        "⚡ Workout Streak",
        f"{current_streak} days"
    )

with col5:
    st.metric(
        "⏱ Total Minutes",
        total_minutes
    )