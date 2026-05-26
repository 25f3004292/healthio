import streamlit as st
from PIL import Image
from google import genai
import os
import json
from dotenv import load_dotenv
from utils.history_utils import load_history, save_history

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="Health.io",
    page_icon="💪",
    layout="wide"
)

# -------------------------
# LOAD ENV VARIABLES
# -------------------------
load_dotenv()

# -------------------------
# PROFILE FILE
# -------------------------
PROFILE_FILE = "data/profile.json"

# -------------------------
# LOAD PROFILE
# -------------------------
def load_profile():

    if os.path.exists(PROFILE_FILE):

        with open(PROFILE_FILE, "r") as file:
            return json.load(file)

    return {}

# Load profile data
profile = load_profile()

# -------------------------
# GEMINI CLIENT
# -------------------------
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# -------------------------
# PAGE UI
# -------------------------
st.title("🍎 AI Food Scanner")

st.write("Upload a food image and get AI nutrition estimates.")

# -------------------------
# SHOW PROFILE INFO
# -------------------------
if profile:

    st.info(
        f"""
        Personalized for:
        {profile.get('name')} |
        Goal: {profile.get('goal')} |
        Activity: {profile.get('activity_level')}
        """
    )

# -------------------------
# IMAGE UPLOADER
# -------------------------
uploaded_file = st.file_uploader(
    "Upload Food Image",
    type=["jpg", "jpeg", "png"]
)

# -------------------------
# PROCESS IMAGE
# -------------------------
if uploaded_file is not None:

    image = Image.open(uploaded_file)

    # Show image
    st.image(
        image,
        caption="Uploaded Food Image",
        use_container_width=True
    )

    # Analyze button
    if st.button("Analyze Food 🚀"):

        with st.spinner("Analyzing food image..."):

            # -------------------------
            # PERSONALIZED PROMPT
            # -------------------------
            prompt = f"""
            Analyze this food image carefully.

            Recognize Indian foods accurately.

            Estimate:
            - food items
            - calories
            - protein
            - carbs
            - fats

            User Profile:
            Name: {profile.get('name', 'User')}
            Age: {profile.get('age', 'Unknown')}
            Gender: {profile.get('gender', 'Unknown')}
            Goal: {profile.get('goal', 'General Fitness')}
            Activity Level: {profile.get('activity_level', 'Moderate')}

            Give personalized nutrition advice based on the user's health goal.

            Keep the response clean and well formatted.
            """

            # -------------------------
            # GEMINI RESPONSE
            # -------------------------
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    image,
                    prompt
                ]
            )

            # -------------------------
            # DISPLAY RESULT
            # -------------------------
            st.subheader("📊 AI Analysis")

            st.write(response.text)

            # -------------------------
            # SAVE HISTORY
            # -------------------------
            save_history({
                "type": "Food Scan",
                "result": response.text
            })