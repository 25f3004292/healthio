# pages/dashboard.py
from utils.meal_utils import load_meal_history 
import streamlit as st
import json
import os
from datetime import datetime
import re
# ---------------------------------
# PAGE CONFIG
# ---------------------------------
st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------------------------
# CUSTOM CSS
# ---------------------------------
st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.dashboard-card {
    padding: 20px;
    border-radius: 15px;
    background-color: #1E1E1E;
    border: 1px solid #2E2E2E;
    margin-bottom: 15px;
}

.big-font {
    font-size: 22px;
    font-weight: bold;
}

.small-font {
    font-size: 14px;
    color: #B0B0B0;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------
# TITLE
# ---------------------------------
st.title("📊 AI Health Dashboard")
st.write("Welcome back! Here's your health overview.")


# ---------------------------------
# HISTORY FILE
# ---------------------------------
HISTORY_FILE = "data/history.json"

# ---------------------------------
# LOAD HISTORY
# ---------------------------------
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r") as file:
            data = json.load(file)
            return data
    except:
        return []

history = load_history()
meal_history = load_meal_history()

def extract_nutrition(food_records):

    calories = 0
    protein = 0

    for record in food_records:

        result = record.get("result", "")

        calorie_match = re.search(
            r'Calories.*?(\d+)\s*-\s*(\d+)\s*kcal',
            result,
            re.IGNORECASE | re.DOTALL
        )

        protein_match = re.search(
            r'Protein.*?(\d+)\s*-\s*(\d+)\s*g',
            result,
            re.IGNORECASE | re.DOTALL
        )

        if calorie_match:

            low = int(calorie_match.group(1))
            high = int(calorie_match.group(2))

            calories += (low + high) // 2

        if protein_match:

            low = int(protein_match.group(1))
            high = int(protein_match.group(2))

            protein += (low + high) // 2

    return calories, protein

# ---------------------------------
# EMPTY STATE
# ---------------------------------
if len(history) == 0:
    st.info("No health history found yet.")
    st.stop()

# ---------------------------------
# FILTER DATA
# ---------------------------------
bmi_records = [item for item in history if item.get("type") == "BMI"]
food_records = [item for item in history if item.get("type") == "Food Scan"]
skin_records = [item for item in history if item.get("type") == "Skin Scan"]

# ---------------------------------
# LATEST RECORDS
# ---------------------------------
latest_bmi = bmi_records[-1] if bmi_records else None
latest_food = food_records[-1] if food_records else None
latest_skin = skin_records[-1] if skin_records else None
# ---------------------------------
# TODAY'S NUTRITION
# ---------------------------------
today = datetime.now().strftime("%Y-%m-%d")

today_food_records = [
    item
    for item in food_records
    if today in str(item.get("timestamp", ""))
]

total_calories, total_protein = extract_nutrition(
    today_food_records
)

calorie_goal = 2500
protein_goal = 120

remaining_calories = max(
    calorie_goal - total_calories,
    0
)

remaining_protein = max(
    protein_goal - total_protein,
    0
)
# ---------------------------------
# HEALTH SCORE
# ---------------------------------
health_score = 0

if latest_bmi:
    bmi_value = latest_bmi.get("bmi", 0)

    if 18.5 <= bmi_value <= 24.9:
        health_score += 40
    else:
        health_score += 20

health_score += min(len(food_records) * 5, 30)
health_score += min(len(skin_records) * 5, 30)

if health_score > 100:
    health_score = 100

# ---------------------------------
# DAILY NUTRITION
# ---------------------------------
st.subheader("🍎 Daily Nutrition")

st.caption(
    f"Today's food scans: {len(today_food_records)}"
)

calorie_progress = min(
    total_calories / calorie_goal,
    1.0
)

protein_progress = min(
    total_protein / protein_goal,
    1.0
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("""
    <div class="dashboard-card">
        <div class="big-font">
            🔥 Calories
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.metric(
        "Consumed",
        f"{total_calories} kcal"
    )

    st.progress(calorie_progress)

    st.caption(
        f"{remaining_calories} kcal remaining"
    )

with col2:

    st.markdown("""
    <div class="dashboard-card">
        <div class="big-font">
            💪 Protein
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.metric(
        "Consumed",
        f"{total_protein} g"
    )

    st.progress(protein_progress)

    st.caption(
        f"{remaining_protein} g remaining"
    )

st.subheader("🍽️ Latest Meal Plan")

if meal_history:

    latest_meal = meal_history[-1]

    st.info(
        f"""
        Goal: {latest_meal['goal']}
        
        Diet Type: {latest_meal['diet_type']}
        
        Budget: ₹{latest_meal['budget']}
        """
    )

    with st.expander("View Meal Plan"):

        st.markdown(latest_meal["meal_plan"])

else:
    st.warning("No meal plans generated yet.")
# ---------------------------------
# TOP METRICS
# ---------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label="BMI Records",
        value=len(bmi_records)
    )

with col2:
    st.metric(
        label="Food Scans",
        value=len(food_records)
    )

with col3:
    st.metric(
        label="Skin Scans",
        value=len(skin_records)
    )

with col4:
    st.metric(
        label="Health Score",
        value=f"{health_score}/100"
    )

with col5:
    st.metric(
        label="Meal Plans",
        value=len(meal_history)
    )




# ---------------------------------
# HEALTH SCORE SECTION
# ---------------------------------
st.subheader("🏆 Health Score")

st.progress(health_score / 100)
health_score += len(meal_history) * 5
if health_score >= 80:
    st.success("Excellent health activity!")
elif health_score >= 50:
    st.warning("Good progress. Keep going!")
else:
    st.error("Start using the app more consistently for more data.")



# ---------------------------------
# LATEST BMI
# ---------------------------------
st.subheader("📏 Latest BMI")

if latest_bmi:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"""
        <div class="dashboard-card">
            <div class="big-font">
                BMI: {latest_bmi.get("bmi")}
            </div>
            <div class="small-font">
                Category: {latest_bmi.get("category")}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="dashboard-card">
            <div class="big-font">
                Recorded On
            </div>
            <div class="small-font">
                {latest_bmi.get("timestamp")}
            </div>
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("No BMI records found.")

# ---------------------------------
# LATEST FOOD SCAN
# ---------------------------------
st.subheader("🍔 Latest Food Scan")

if latest_food:
    st.markdown(f"""
    <div class="dashboard-card">
        <div class="small-font">
            {latest_food.get("result")}
        </div>
    </div>
    """, unsafe_allow_html=True)

else:
    st.info("No food scans found.")

# ---------------------------------
# LATEST SKIN SCAN
# ---------------------------------
st.subheader("🧴 Latest Skin Scan")

if latest_skin:
    st.markdown(f"""
    <div class="dashboard-card">
        <div class="small-font">
            {latest_skin.get("result")}
        </div>
    </div>
    """, unsafe_allow_html=True)

else:
    st.info("No skin scans found.")

# ---------------------------------
# RECENT ACTIVITY
# ---------------------------------
st.subheader("🕒 Recent Activity")

recent_history = history[-5:]
recent_history.reverse()

for item in recent_history:

    record_type = item.get("type", "Unknown")
    timestamp = item.get("timestamp", "Unknown Time")

    with st.expander(f"{record_type} • {timestamp}"):

        for key, value in item.items():

            if key != "type":
                st.write(f"**{key.capitalize()}**: {value}")

# ---------------------------------
# FOOTER
# ---------------------------------
st.divider()

st.caption("AI Health App • Dashboard")