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
# TITLE
# ---------------------------------
st.title("👤 User Profile")

st.write("Personalize your AI health experience.")

# ---------------------------------
# INPUTS
# ---------------------------------
name = st.text_input(
    "Name",
    value=profile.get("name", "")
)

age = st.number_input(
    "Age",
    min_value=1,
    max_value=100,
    value=profile.get("age", 18)
)

gender = st.selectbox(
    "Gender",
    ["Male", "Female", "Other"],
    index=0
)

height = st.number_input(
    "Height (cm)",
    min_value=50,
    max_value=250,
    value=profile.get("height", 170)
)

weight = st.number_input(
    "Weight (kg)",
    min_value=20,
    max_value=300,
    value=profile.get("weight", 70)
)

goal = st.selectbox(
    "Fitness Goal",
    [
        "Weight Loss",
        "Muscle Gain",
        "Maintenance",
        "General Fitness"
    ]
)

activity_level = st.selectbox(
    "Activity Level",
    [
        "Low",
        "Moderate",
        "High"
    ]
)

diet_preference = st.selectbox(
    "Dietary Preference",
    [
        "None",
        "Vegetarian",
        "Vegan",
        "Non-Vegetarian",
        "Eggitarian"
    ]
)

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