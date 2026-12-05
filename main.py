import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="Health.io · AI Health Assistant",
    page_icon="💪",
    layout="wide"
)

# -------------------------
# AUTH GATE
# -------------------------
if "username" not in st.session_state or not st.session_state["username"]:
    from auth import show_auth_page
    st.navigation([st.Page(show_auth_page, title="Login", icon="🔐")], position="hidden")
    username = show_auth_page()
    if username:
        st.session_state["username"] = username
        st.rerun()
    st.stop()

# -------------------------
# USER IS LOGGED IN FROM HERE
# -------------------------
from auth import logout, get_current_user
from ai.llm import provider_label

username = get_current_user()

pages = {
    "": [
        st.Page("views/0_assistant.py", title="AI Assistant", icon="💬", default=True),
        st.Page("views/1_🏠_Dashboard.py", title="Dashboard", icon="🏠"),
    ],
    "Scan": [
        st.Page("views/3_🍎_Food_Scanner.py", title="Food Scanner", icon="🍎"),
        st.Page("views/4_🧴_Skin_Scan.py", title="Skin Scan", icon="🧴"),
    ],
    "Plan": [
        st.Page("views/5_🍽️meal_planner.py", title="Meal Planner", icon="🍽️"),
        st.Page("views/6_🏋️workout_planner.py", title="Workout Planner", icon="🏋️"),
    ],
    "Track": [
        st.Page("views/7_📊workout_analytics.py", title="Workout Analytics", icon="📊"),
        st.Page("views/2_💪_BMI.py", title="BMI Calculator", icon="⚖️"),
        st.Page("views/8_📜_History.py", title="History", icon="📜"),
        st.Page("views/9_👤_profile.py", title="Profile", icon="👤"),
    ],
}
page = st.navigation(pages)

# -------------------------
# SIDEBAR (shown on every page)
# -------------------------
with st.sidebar:
    st.title("💪 Health.io")
    st.write("Your personal AI health assistant for fitness, nutrition, skincare & more.")
    st.caption(f"AI engine: {provider_label()}")
    st.divider()
    st.caption(f"Logged in as: **{username}**")
    if st.button("🚪 Logout"):
        logout()

page.run()
