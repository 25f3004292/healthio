import streamlit as st
from ai.workout_ai import generate_workout
from utils.timer_utils import (
    init_timer,
    start_timer,
    pause_timer,
    resume_timer,
    update_timer
)
from utils.calorie_utils import total_calories
from utils.workout_utils import (
    save_workout,
    save_completed_workout
)
# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Workout")

# ---------------- TITLE ----------------
st.title("🏋 AI Workout Planner")

# ---------------- TIMER INIT ----------------
init_timer()

# ---------------- INPUTS ----------------
goal = st.selectbox(
    "Goal",
    ["Fat Loss", "Muscle Gain", "Fitness"]
)

level = st.selectbox(
    "Experience",
    ["Beginner", "Intermediate", "Advanced"]
)

location = st.selectbox(
    "Location",
    ["Home", "Gym"]
)

duration = st.slider(
    "Workout Duration",
    20,
    120,
    45
)

rest = st.slider(
    "Rest Time",
    10,
    60,
    30
)

# ---------------- SESSION STATES ----------------
if "i" not in st.session_state:
    st.session_state.i = 0

if "cal" not in st.session_state:
    st.session_state.cal = 0

if "workout" not in st.session_state:
    st.session_state.workout = []

if "exercise_done" not in st.session_state:
    st.session_state.exercise_done = False

if "workout_started" not in st.session_state:
    st.session_state.workout_started = False

if "mode" not in st.session_state:
    st.session_state.mode = "exercise"

if "rest_done" not in st.session_state:
    st.session_state.rest_done = False

if "workout_complete" not in st.session_state:
    st.session_state.workout_complete = False

# ---------------- GENERATE WORKOUT ----------------
if st.button("Generate Workout"):

    st.session_state.workout = generate_workout(
        goal,
        level,
        location,
        duration,
        rest
    )

    # RESET STATES
    st.session_state.i = 0
    st.session_state.cal = 0

    st.session_state.exercise_done = False
    st.session_state.rest_done = False

    st.session_state.mode = "exercise"

    st.session_state.workout_started = False
    st.session_state.workout_complete = False

    # STOP TIMER
    st.session_state.timer_running = False
    st.session_state.timer_paused = False
    st.session_state.remaining_time = 0

    save_workout(
        st.session_state.workout,
        0
    )

# ---------------- WORKOUT SESSION ----------------
if st.session_state.workout:

    workout = st.session_state.workout
    i = st.session_state.i

    # ---------------- COMPLETE SCREEN ----------------
    if st.session_state.workout_complete:

        st.balloons()

        st.success("🏆 Workout Completed!")

        st.metric(
            "🔥 Total Calories Burned",
            total_calories(st.session_state.cal)
        )

        if st.button("💾 Save Workout"):

            save_completed_workout(
                workout,
                st.session_state.cal
            )

            st.success("Workout Saved ✅")

        st.stop()

    # ---------------- SAFETY ----------------
    if i >= len(workout):

        st.success("Workout Completed ✅")
        st.stop()

    ex = workout[i]

    # ---------------- PROGRESS ----------------
    total_exercises = len(workout)

    progress_percent = (
        (i + 1) / total_exercises
    )

    st.write(
        f"Exercise {i + 1} / {total_exercises}"
    )

    st.progress(progress_percent)

    # ---------------- WORKOUT OVERVIEW ----------------
    st.subheader("📋 Today's Workout Plan")

    for n, w in enumerate(workout, start=1):

        if n - 1 < i:
            status = "✅"

        elif n - 1 == i:
            status = "🏋"

        else:
            status = "⬜"

        st.write(
            f"{status} {n}. {w['name']} - {w['time']} sec"
        )

    st.divider()

    # ---------------- CURRENT MODE ----------------
    if st.session_state.mode == "exercise":

        st.subheader(f"🏋 {ex['name']}")

        st.write(f"⏱ {ex['time']} sec")
        st.write(f"🔥 {ex['cal']} cal")

        yt = (
            f"https://youtube.com/results?"
            f"search_query={ex['name']} exercise"
        )

        st.markdown(f"[▶ Watch Exercise]({yt})")

    else:

        st.subheader("😴 Rest Time")

        st.write(f"⏱ {rest} sec")

    # ---------------- START BUTTON ----------------
    if not st.session_state.timer_running:

        if st.session_state.mode == "exercise":

            if st.button("▶ Start Exercise"):

                st.session_state.workout_started = True
                st.session_state.exercise_done = False

                start_timer(
                    ex["time"],
                    "Exercise"
                )

                st.rerun()

        else:

            if st.button("▶ Start Rest"):

                st.session_state.rest_done = False

                start_timer(
                    rest,
                    "Rest"
                )

                st.rerun()

    # ---------------- TIMER DISPLAY ----------------
    if st.session_state.timer_running:

        remaining = st.session_state.remaining_time

        if st.session_state.mode == "exercise":
            total_time = ex["time"]
        else:
            total_time = rest

        st.subheader(
            f"⏱ {st.session_state.timer_type}: {remaining}s"
        )

        progress = (
            total_time - remaining
        ) / total_time

        st.progress(progress)

        # ---------------- PAUSE / RESUME ----------------
        col1, col2 = st.columns(2)

        with col1:

            if st.button("⏸ Pause"):
                pause_timer()

        with col2:

            if st.button("▶ Resume"):
                resume_timer()

        # ---------------- STATUS ----------------
        if st.session_state.timer_paused:
            st.warning("⏸ Timer Paused")
        else:
            st.success("▶ Timer Running")

        update_timer()

    # ---------------- TIMER COMPLETE ----------------
    if (
        st.session_state.workout_started
        and not st.session_state.timer_running
        and st.session_state.remaining_time == 0
    ):

        # ---------------- EXERCISE COMPLETE ----------------
        if (
            st.session_state.mode == "exercise"
            and not st.session_state.exercise_done
        ):

            st.success("✅ Exercise Complete")

            st.session_state.cal += ex["cal"]

            st.session_state.exercise_done = True

            # START REST
            st.session_state.mode = "rest"

            st.session_state.rest_done = False

            start_timer(
                rest,
                "Rest"
            )

            st.rerun()

        # ---------------- REST COMPLETE ----------------
        elif (
            st.session_state.mode == "rest"
            and not st.session_state.rest_done
        ):

            st.success("✅ Rest Complete")

            st.session_state.rest_done = True

            # NEXT EXERCISE
            if i < len(workout) - 1:

                st.session_state.i += 1

                st.session_state.exercise_done = False
                st.session_state.rest_done = False

                st.session_state.mode = "exercise"

                st.session_state.workout_started = False

                st.session_state.timer_running = False
                st.session_state.timer_paused = False
                st.session_state.remaining_time = 0

                st.rerun()

            else:

                st.session_state.workout_complete = True

                st.rerun()

    # ---------------- NAVIGATION ----------------
    c1, c2, c3 = st.columns(3)

    # PREVIOUS
    with c1:

        if st.button("⬅ Previous"):

            if i > 0:

                st.session_state.timer_running = False
                st.session_state.timer_paused = False
                st.session_state.remaining_time = 0

                st.session_state.i -= 1

                st.session_state.exercise_done = False
                st.session_state.rest_done = False

                st.session_state.mode = "exercise"

                st.session_state.workout_started = False

                st.rerun()

    # NEXT
    with c2:

        if st.button("➡ Next"):

            if i < len(workout) - 1:

                st.session_state.timer_running = False
                st.session_state.timer_paused = False
                st.session_state.remaining_time = 0

                st.session_state.i += 1

                st.session_state.exercise_done = False
                st.session_state.rest_done = False

                st.session_state.mode = "exercise"

                st.session_state.workout_started = False

                st.rerun()

    # REDO
    with c3:

        if st.button("🔄 Redo"):

            st.session_state.exercise_done = False

            st.session_state.mode = "exercise"

            st.session_state.workout_started = True

            start_timer(
                ex["time"],
                "Exercise"
            )

            st.rerun()

    # ---------------- CALORIES ----------------
    st.metric(
        "🔥 Total Calories",
        total_calories(st.session_state.cal)
    )

    # ---------------- END WORKOUT ----------------
    if st.button("🛑 End Workout"):

        st.session_state.timer_running = False
        st.session_state.timer_paused = False
        st.session_state.remaining_time = 0

        save_completed_workout(
            workout,
            st.session_state.cal
        )

        st.session_state.workout_complete = True

        st.rerun()