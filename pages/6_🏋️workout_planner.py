import streamlit as st

# Auth Gate for sub-pages
if "username" not in st.session_state or not st.session_state["username"]:
    st.warning("Please log in on the main page first!")
    st.stop()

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
from utils.progress_utils import (
    load_stats,
    update_stats
)

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Workout Planner",
    page_icon="🏋️",
    layout="wide"
)

# ---------------- USERNAME ----------------

username = st.session_state["username"]

# ---------------- CUSTOM UI ----------------

st.markdown("""
<style>

/* MAIN */

.main {
    background: linear-gradient(to bottom right, #0f172a, #111827);
    color: white;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* HERO */

.hero-box {
    background: linear-gradient(135deg, #1e293b, #111827);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 24px;
    padding: 35px;
    margin-bottom: 30px;
}

.hero-title {
    font-size: 44px;
    font-weight: 800;
    color: white;
    margin-bottom: 10px;
}

.hero-subtitle {
    font-size: 17px;
    color: #cbd5e1;
    line-height: 1.7;
}

/* GLASS CARD */

.glass-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 22px;
    padding: 24px;
    margin-bottom: 20px;
}

/* SECTION TITLE */

.section-title {
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 20px;
    color: white;
}

/* BUTTONS */

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #06b6d4, #0891b2);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 14px;
    font-size: 16px;
    font-weight: 700;
    transition: 0.3s;
}

.stButton > button:hover {
    transform: scale(1.02);
    background: linear-gradient(90deg, #0891b2, #0e7490);
}

/* LABELS */

.stSelectbox label,
.stSlider label {
    color: white !important;
    font-weight: 600 !important;
}

/* METRICS */

[data-testid="metric-container"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    padding: 18px;
    border-radius: 18px;
}

/* PROGRESS */

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #06b6d4, #22c55e);
}

/* SUCCESS */

.stSuccess,
.stWarning,
.stInfo {
    border-radius: 14px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- STATS ----------------

stats = load_stats()

# ---------------- HERO ----------------

st.markdown("""
<div class="hero-box">

<div class="hero-title">
🏋️ AI Workout Planner
</div>

<div class="hero-subtitle">
Generate intelligent AI-powered workouts based on your fitness goals,
experience level, workout location, and preferred duration.
Track calories, monitor progress, and build your workout streak.
</div>

</div>
""", unsafe_allow_html=True)

# ---------------- TOP METRICS ----------------

m1, m2 = st.columns(2)

with m1:
    st.metric(
        "🔥 Workout Streak",
        stats.get("streak", 0)
    )

with m2:
    st.metric(
        "🔥 Calories Burned",
        total_calories(st.session_state.cal) if "cal" in st.session_state else 0
    )

# ---------------- TIMER INIT ----------------

init_timer()

# ---------------- INPUT SECTION ----------------

st.markdown(
    '<div class="section-title">⚙️ Workout Preferences</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="glass-card">', unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    goal = st.selectbox(
        "🎯 Goal",
        ["Fat Loss", "Muscle Gain", "Fitness"]
    )

    level = st.selectbox(
        "📈 Experience",
        ["Beginner", "Intermediate", "Advanced"]
    )

with c2:
    location = st.selectbox(
        "📍 Location",
        ["Home", "Gym"]
    )

    duration = st.slider(
        "⏱ Workout Duration ( in minutes )",
        20,
        120,
        45
    )

rest = st.slider(
    "😴 Rest Time ( in seconds )",
    10,
    60,
    30
)

st.markdown('</div>', unsafe_allow_html=True)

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

if st.button("✨ Generate AI Workout"):

    st.session_state.workout = generate_workout(
        goal,
        level,
        location,
        duration,
        rest,
        username=username  # pass username for user-scoped stats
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

        update_stats()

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

            st.success("Workout Saved Successfully ✅")

        st.stop()

    # ---------------- SAFETY ----------------

    if i >= len(workout):
        st.success("Workout Completed ✅")
        st.stop()

    ex = workout[i]

    # ---------------- PROGRESS ----------------

    total_exercises = len(workout)
    progress_percent = ((i + 1) / total_exercises)

    st.markdown(
        '<div class="section-title">📊 Workout Progress</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    st.write(
        f"### Exercise {i + 1} / {total_exercises}"
    )

    st.progress(progress_percent)
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- WORKOUT OVERVIEW ----------------

    st.markdown(
        '<div class="section-title">📋 Today\'s Workout Plan</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    for n, w in enumerate(workout, start=1):

        if n - 1 < i:
            status = "✅"
        elif n - 1 == i:
            status = "🏋️"
        else:
            status = "⬜"

        st.write(
            f"{status} {n}. {w['name']} - {w['time']} sec"
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- CURRENT MODE ----------------

    st.markdown(
        '<div class="section-title">🚀 Current Session</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    if st.session_state.mode == "exercise":

        st.subheader(f"🏋️ {ex['name']}")
        st.write(f"⏱ Duration: {ex['time']} sec")
        st.write(f"🔥 Calories: {ex['cal']} cal")

        yt = (
            f"https://youtube.com/results?"
            f"search_query={ex['name']} exercise"
        )

        st.markdown(f"[▶ Watch Exercise Tutorial]({yt})")

    else:
        st.subheader("😴 Rest Time")
        st.write(f"⏱ Rest Duration: {rest} sec")

    st.markdown('</div>', unsafe_allow_html=True)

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

        st.markdown(
            '<div class="section-title">⏱ Live Timer</div>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)

        st.subheader(
            f"⏱ {st.session_state.timer_type}: {remaining}s"
        )

        progress = (total_time - remaining) / total_time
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

        st.markdown('</div>', unsafe_allow_html=True)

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

    st.markdown(
        '<div class="section-title">🎮 Workout Controls</div>',
        unsafe_allow_html=True
    )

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