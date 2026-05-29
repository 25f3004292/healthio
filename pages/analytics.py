import streamlit as st

from collections import defaultdict

from utils.workout_utils import (
    load_completed_workouts,
    delete_completed_workout,
    delete_all_completed_workouts
)

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Analytics",
    layout="wide"
)

# ---------------- TITLE ----------------

st.title("📊 Workout Analytics")

# ---------------- LOAD WORKOUTS ----------------

workouts = load_completed_workouts()

# ---------------- EMPTY STATE ----------------

if not workouts:

    st.info("No completed workouts found.")

    st.stop()

# ---------------- DELETE ALL BUTTON ----------------

col1, col2 = st.columns([1, 5])

with col1:

    if st.button("🗑 Delete All"):

        delete_all_completed_workouts()

        st.success("All workouts deleted.")

        st.rerun()

# ---------------- GROUP WORKOUTS BY DATE ----------------

workouts_by_day = defaultdict(list)

for idx, workout in enumerate(workouts):

    completed_at = workout.get(
        "completed_at",
        "Unknown Date"
    )

    date = completed_at.split(" ")[0]

    workouts_by_day[date].append((idx, workout))

# ---------------- DISPLAY ANALYTICS ----------------

for date, day_workouts in reversed(workouts_by_day.items()):

    st.header(f"📅 {date}")

    for idx, workout in day_workouts:

        with st.container(border=True):

            # ---------------- TOP METRICS ----------------

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "🔥 Calories",
                    f"{workout.get('total_calories', 0)} kcal"
                )

            with col2:

                st.metric(
                    "⏱ Duration",
                    f"{workout.get('duration', 0)} min"
                )

            with col3:

                st.metric(
                    "🏋 Exercises",
                    workout.get("exercise_count", 0)
                )

            with col4:

                if st.button(
                    "❌ Delete",
                    key=f"delete_{idx}"
                ):

                    delete_completed_workout(idx)

                    st.success("Workout deleted.")

                    st.rerun()

            # ---------------- GOAL ----------------

            goal = workout.get("goal", "Workout")

            st.subheader(f"🎯 Goal: {goal}")

            # ---------------- COMPLETION TIME ----------------

            st.caption(
                f"Completed at: {completed_at}"
            )

            # ---------------- EXERCISES ----------------

            st.markdown("### Exercises")

            exercises = workout.get("workout", [])

            if exercises:

                for ex in exercises:

                    name = ex.get("name", "Exercise")

                    time = ex.get("time", 0)

                    calories = ex.get("cal", 0)

                    st.write(
                        f"✅ {name} — "
                        f"{time} sec — "
                        f"{calories} cal"
                    )

            else:

                st.warning("No exercises found.")