import streamlit as st
from PIL import Image
from google import genai
from dotenv import load_dotenv
from utils.history_utils import load_history , save_history
import os
import json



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
st.title("🧴 AI Skin Scan")

st.write("Upload a face image for AI skincare suggestions.")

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
    "Upload Face Image",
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
        caption="Uploaded Face Image",
        use_container_width=True
    )

    # Analyze button
    if st.button("Analyze Skin ✨"):

        with st.spinner("Scanning skin..."):

            prompt = f"""
            Analyze this face image.

            Detect possible:
            - acne
            - pimples
            - oily skin
            - dryness
            - dark circles
            - pigmentation
            - redness

            Then provide:

            1. Skin issues detected
            2. Skincare tips
            3. Home remedies
            4. Product suggestions

            Rules:
            - Use short bullet points
            - Use simple English
            - Keep answers concise
            - Avoid long paragraphs

            User Profile:
            Name: {profile.get('name', 'User')}
            Age: {profile.get('age', 'Unknown')}
            Gender: {profile.get('gender', 'Unknown')}
            Goal: {profile.get('goal', 'General Fitness')}
            Activity Level: {profile.get('activity_level', 'Moderate')}

            Give personalized nutrition advice based on the user's health goal.

            Keep the response clean and well formatted.
            """

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    image,
                    prompt
                ]
            )

            st.subheader("✨ AI Skin Analysis")

            st.write(response.text)

            save_history({
    "type": "Skin Scan",
    "result": response.text
})