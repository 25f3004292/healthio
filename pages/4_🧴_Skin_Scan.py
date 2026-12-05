import streamlit as st
# Auth Gate for sub-pages
if "username" not in st.session_state or not st.session_state["username"]:
    st.warning("Please log in on the main page first!")
    st.stop()

from PIL import Image
from ai.llm import AIError, generate, provider_label
# Explicitly grab user-scoped data engines
from utils.history_utils import load_history, save_history_item
from ai.context import load_profile
from datetime import datetime

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(
    page_title="Health.io",
    page_icon="💪",
    layout="wide"
)

# -------------------------
# CUSTOM UI
# -------------------------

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
    max-width: 1300px;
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
    padding: 24px;
    margin-bottom: 20px;
}

/* SECTION TITLES */

.section-title {
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 18px;
    color: white;
}

/* BUTTON */

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #8b5cf6, #7c3aed);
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
    background: linear-gradient(90deg, #7c3aed, #6d28d9);
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 18px;
}

/* INFO BOX */

.stInfo {
    border-radius: 14px;
}

/* SUCCESS */

.stSuccess {
    border-radius: 14px;
}

/* IMAGE */

img {
    border-radius: 18px;
}

</style>
""", unsafe_allow_html=True)

# Grab the active user session context
username = st.session_state["username"]

# Load profile data safely using your new backend file handler
profile = load_profile(username)

# -------------------------
# HERO SECTION
# -------------------------

st.caption(f"AI engine: {provider_label()} · Your photo is sent to the AI provider for analysis and is not stored by Health.io.")

st.markdown("""
<div class="hero-box">

<div class="hero-title">
🧴 AI Skin Scan
</div>

<div class="hero-subtitle">
Upload your face image and receive AI-powered skincare analysis,
skin issue detection, personalized skincare suggestions,
nutrition advice, and wellness recommendations instantly.
</div>

</div>
""", unsafe_allow_html=True)

# -------------------------
# PROFILE INFO
# -------------------------

if profile and profile.get('name'):
    st.info(
        f"""
        👤 Personalized for: **{profile.get('name')}** 🎯 Goal: **{profile.get('goal', 'General Fitness')}** 🏃 Activity Level: **{profile.get('activity_level', 'Moderate')}**
        """
    )
else:
    st.warning("⚠️ Profile metrics not configured yet. Go to the Profile page to sync personalized AI recommendations.")

# -------------------------
# MAIN LAYOUT
# -------------------------

col1, col2 = st.columns([1, 1])

# -------------------------
# LEFT SECTION
# -------------------------

with col1:

    st.markdown(
        '<div class="section-title">📤 Upload Face Image</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    source = st.radio("Image source", ["📁 Upload", "📷 Camera"], horizontal=True, label_visibility="collapsed")
    if source == "📷 Camera":
        uploaded_file = st.camera_input("Take a well-lit, front-facing selfie")
    else:
        uploaded_file = st.file_uploader(
        "Upload Face Image",
        type=["jpg", "jpeg", "png", "webp"]
    )

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# RIGHT SECTION
# -------------------------

with col2:

    st.markdown(
        '<div class="section-title">🖼️ Preview</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    if uploaded_file is not None:

        image = Image.open(uploaded_file)

        st.image(
            image,
            caption="Uploaded Face Image",
            width="stretch"
        )

    else:

        st.info("Upload an image to preview it here.")

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# PROCESS IMAGE
# -------------------------

if uploaded_file is not None:

    image = Image.open(uploaded_file)

    if st.button("✨ Analyze Skin"):

        with st.spinner("AI is scanning your skin..."):

            prompt = f"""
            Look at this face photo and give a cosmetic, non-medical skin check.

            Check for these common, everyday concerns only:
            acne / pimples, oily skin, dryness, dark circles, pigmentation / uneven tone, redness.
            If the photo is not a clear face, say so and ask for a well-lit, front-facing photo.

            Format the answer in Markdown with exactly these sections:

            ### 🔍 What I can see
            Bullet list: concern — severity (mild / moderate / noticeable) — one-line reason.
            Only list concerns you can actually see.

            ### 🧴 Daily routine
            A short AM and PM routine (cleanser, treatment, moisturiser, sunscreen) with
            common, affordable ingredient types (e.g. niacinamide, salicylic acid) — no brand names required.

            ### 🌿 Home remedies
            2-4 simple, safe home remedies for the concerns found (e.g. cold compress for dark circles).

            ### 🥗 Lifestyle & nutrition
            2-4 bullets on sleep, hydration and food, tailored to the goal: {profile.get('goal', 'General Fitness')}.

            ### ⚠️ See a dermatologist if
            1-2 bullets on warning signs relevant to what you saw.

            Rules: simple English, short bullets, no long paragraphs, never name a disease as a diagnosis.

            User profile: age {profile.get('age', 'Unknown')}, gender {profile.get('gender', 'Unknown')},
            activity level {profile.get('activity_level', 'Moderate')}.
            """

            try:
                response_text = generate(prompt, image=image, max_tokens=2048)
            except AIError as e:
                st.error(f"⚠️ {e}")
                st.stop()

            st.markdown(
                '<div class="section-title">✨ AI Skin Analysis</div>',
                unsafe_allow_html=True
            )

            st.markdown('<div class="glass-card">', unsafe_allow_html=True)

            st.markdown(response_text)

            st.markdown('</div>', unsafe_allow_html=True)

            # -------------------------
            # USER-SCOPED SAVE HISTORY
            # -------------------------
            save_history_item(username, {
                "type": "Skin Scan",
                "result": response_text,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            st.success("Skin analysis completed successfully!")
            st.caption(
                "Health.io gives cosmetic, general-wellness suggestions only. It is not a medical "
                "diagnosis. Patch-test new products and see a dermatologist for anything persistent or painful."
            )