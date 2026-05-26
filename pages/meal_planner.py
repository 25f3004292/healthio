import streamlit as st
import json
import os
from datetime import datetime

from ai.meal_ai import generate_meal_plan
from ai.chatbot import get_ai_response
from ai.prompts import build_health_prompt
from ai.context import load_profile

# -----------------------------------
# PAGE CONFIG
# -----------------------------------

st.set_page_config(
    page_title="AI Meal Planner",
    layout="wide"
)

st.title("🍽️ AI Meal Planner")
st.caption("Personalized AI meal planning assistant")

# -----------------------------------
# LOAD PROFILE
# -----------------------------------

profile = load_profile()

# -----------------------------------
# FILE PATH
# -----------------------------------

MEAL_HISTORY_PATH = "data/meal_history.json"

# -----------------------------------
# LOAD MEAL HISTORY
# -----------------------------------

def load_meal_history():

    if not os.path.exists(MEAL_HISTORY_PATH):
        return []

    try:
        with open(MEAL_HISTORY_PATH, "r") as file:
            return json.load(file)

    except:
        return []


# -----------------------------------
# SAVE MEAL PLAN
# -----------------------------------

def save_meal_plan(data):

    history = load_meal_history()

    history.append(data)

    with open(MEAL_HISTORY_PATH, "w") as file:
        json.dump(history, file, indent=4)


# -----------------------------------
# SESSION STATE
# -----------------------------------

if "meal_plan" not in st.session_state:
    st.session_state.meal_plan = ""

if "meal_chat" not in st.session_state:
    st.session_state.meal_chat = []

# -----------------------------------
# USER INPUTS
# -----------------------------------

col1, col2 = st.columns(2)

with col1:

    goal = st.selectbox(
        "Goal",
        [
            "Fat Loss",
            "Muscle Gain",
            "Maintenance"
        ]
    )

    diet_type = st.selectbox(
        "Diet Type",
        [
            "Vegetarian",
            "Non-Vegetarian",
            "Eggetarian"
        ]
    )

with col2:

    budget = st.number_input(
        "budget per day",
        min_value=30,
        value=50
    )

    meals = st.slider(
        "Meals Per Day",
        3,
        6,
        4
    )

# -----------------------------------
# GENERATE MEAL PLAN
# -----------------------------------

if st.button("Generate Meal Plan"):

    with st.spinner("Generating AI meal plan..."):

        meal_plan = generate_meal_plan(
            goal=goal,
            diet_type=diet_type,
            budget=budget,
            meals=meals,
            profile=profile
        )

        st.session_state.meal_plan = meal_plan

    st.success("Meal Plan Generated!")

# -----------------------------------
# DISPLAY MEAL PLAN
# -----------------------------------

if st.session_state.meal_plan:

    st.markdown("## 📋 Your Meal Plan")

    st.markdown(st.session_state.meal_plan)

    # -----------------------------------
    # SAVE BUTTON
    # -----------------------------------

    if st.button("💾 Save Meal Plan"):

        save_data = {
            "timestamp": str(datetime.now()),
            "goal": goal,
            "diet_type": diet_type,
            "budget": budget,
            "meal_plan": st.session_state.meal_plan
        }

        save_meal_plan(save_data)

        st.success("Meal Plan Saved!")

    # -----------------------------------
    # DOWNLOAD BUTTON
    # -----------------------------------

    st.download_button(
        label="⬇️ Download Meal Plan",
        data=st.session_state.meal_plan,
        file_name="meal_plan.txt",
        mime="text/plain"
    )

# -----------------------------------
# CHATBOT SECTION
# -----------------------------------

st.divider()

st.subheader("🤖 Meal Plan AI Assistant")

st.caption("Ask questions about your meal plan")

# DISPLAY CHAT

for msg in st.session_state.meal_chat:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# USER INPUT

user_input = st.chat_input("Ask about diet, calories, protein, meals...")

if user_input:

    # USER MESSAGE

    st.session_state.meal_chat.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    # BUILD PROMPT

    combined_context = f"""
    Current Meal Plan:
    {st.session_state.meal_plan}

    User Question:
    {user_input}
    """

    prompt = build_health_prompt(
        combined_context,
        profile=profile
    )

    # AI RESPONSE

    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            response = get_ai_response(prompt)

            st.markdown(response)

    st.session_state.meal_chat.append(
        {
            "role": "assistant",
            "content": response
        }
    )

# -----------------------------------
# SAVED MEAL PLANS
# -----------------------------------

st.divider()

st.subheader("📚 Saved Meal Plans")

history = load_meal_history()

if history:

    for item in reversed(history):

        with st.expander(
            f"{item['goal']} • {item['diet_type']} • {item['timestamp']}"
        ):

            st.markdown(item["meal_plan"])

else:
    st.info("No saved meal plans yet.")