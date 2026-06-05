import streamlit as st
import json
import os

# ---------------------------------
# PAGE CONFIG
# ---------------------------------

st.set_page_config(
    page_title="Profile",
    page_icon="👤",
    layout="centered"
)

# ---------------------------------
# CUSTOM UI
# ---------------------------------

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
    max-width: 850px;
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
    font-size: 42px;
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
    padding: 28px;
    margin-bottom: 20px;
}

/* SECTION TITLE */

.section-title {
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 20px;
    color: white;
}

/* INPUT LABELS */

.stTextInput label,
.stNumberInput label,
.stSelectbox label {
    color: white !important;
    font-weight: 600 !important;
}

/* BUTTON */

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #22c55e, #16a34a);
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
    background: linear-gradient(90deg, #16a34a, #15803d);
}

/* SUCCESS */

.stSuccess {
    border-radius: 14px;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------
# FILE PATH
# ---------------------------------

PROFILE_FILE = "data/profile.json"

# ---------------------------------
# LOAD PROFILE
# ---------------------------------

def load_profile():

    if os.path.exists(PROFILE_FILE):

        with open(PROFILE_FILE, "r") as file:
            return json.load(file)

    return {}

# ---------------------------------
# SAVE PROFILE
# ---------------------------------

def save_profile(data):

    with open(PROFILE_FILE, "w") as file:
        json.dump(data, file, indent=4)

# ---------------------------------
# LOAD EXISTING DATA
# ---------------------------------

profile = load_profile()

# ---------------------------------
# HERO SECTION
# ---------------------------------

st.markdown("""
<div class="hero-box">

<div class="hero-title">
👤 User Profile
</div>

<div class="hero-subtitle">
Personalize your AI health and wellness experience.
Your profile helps the AI generate smarter workouts,
meal plans, recovery suggestions, and recommendations.
</div>

</div>
""", unsafe_allow_html=True)

# ---------------------------------
# PROFILE SECTION
# ---------------------------------

st.markdown(
    '<div class="section-title">📝 Bio</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="glass-card">', unsafe_allow_html=True)

# ---------------------------------
# ROW 1
# ---------------------------------

col1, col2 = st.columns(2)

with col1:

    name = st.text_input(
        "👤 Name",
        value=profile.get("name", "")
    )

with col2:

    age = st.number_input(
        "🎂 Age",
        min_value=1,
        max_value=100,
        value=profile.get("age", 18)
    )

# ---------------------------------
# ROW 2
# ---------------------------------

col3, col4 = st.columns(2)

with col3:

    gender = st.selectbox(
        "⚧ Gender",
        ["Male", "Female", "Other"],
        index=0
    )

with col4:

    activity_level = st.selectbox(
        "🏃 Activity Level",
        [
            "Low",
            "Moderate",
            "High"
        ]
    )

# ---------------------------------
# ROW 3
# ---------------------------------

col5, col6 = st.columns(2)

with col5:

    height = st.number_input(
        "📏 Height (cm)",
        min_value=50,
        max_value=250,
        value=profile.get("height", 170)
    )

with col6:

    weight = st.number_input(
        "⚖️ Weight (kg)",
        min_value=20,
        max_value=300,
        value=profile.get("weight", 70)
    )

# ---------------------------------
# ROW 4
# ---------------------------------

goal = st.selectbox(
    "🎯 Fitness Goal",
    [
        "Weight Loss",
        "Muscle Gain",
        "Maintenance",
        "General Fitness"
    ]
)

diet_preference = st.selectbox(
    "🥗 Dietary Preference",
    [
        "None",
        "Vegetarian",
        "Vegan",
        "Non-Vegetarian",
        "Eggitarian"
    ]
)

st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------
# SAVE BUTTON
# ---------------------------------

if st.button("💾 Save Profile"):

    profile_data = {

        "name": name,
        "age": age,
        "gender": gender,
        "height": height,
        "weight": weight,
        "goal": goal,
        "activity_level": activity_level,
        "diet_preference": diet_preference
    }

    save_profile(profile_data)

    st.success("Profile saved successfully!")