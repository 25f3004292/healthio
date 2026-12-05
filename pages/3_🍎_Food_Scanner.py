import streamlit as st

# Auth Gate for sub-pages
if "username" not in st.session_state or not st.session_state["username"]:
    st.warning("Please log in on the main page first!")
    st.stop()

from PIL import Image
from ai.llm import AIError, extract_json, generate, provider_label
from utils.history_utils import load_history, save_history_item
from ai.context import load_profile
from datetime import datetime
from utils.nutrition_utils import add_nutrition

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

.main {
    background: linear-gradient(to bottom right, #0f172a, #111827);
    color: white;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1300px;
}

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

.glass-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 22px;
    padding: 24px;
    margin-bottom: 20px;
}

.section-title {
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 18px;
    color: white;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #f97316, #ea580c);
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
    background: linear-gradient(90deg, #ea580c, #c2410c);
}

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 18px;
}

.stInfo { border-radius: 14px; }
.stSuccess { border-radius: 14px; }
img { border-radius: 18px; }

</style>
""", unsafe_allow_html=True)

# -------------------------
# LOAD ENV + PROFILE
# -------------------------

username = st.session_state["username"]
profile = load_profile(username)

# -------------------------
# HERO SECTION
# -------------------------

st.caption(f"AI engine: {provider_label()}")

st.markdown("""
<div class="hero-box">
<div class="hero-title">🍎 AI Food Scanner</div>
<div class="hero-subtitle">
Upload your meal image and receive AI-powered nutrition analysis,
calorie estimation, macro breakdown, and personalized health advice
based on your fitness goals.
</div>
</div>
""", unsafe_allow_html=True)

# -------------------------
# PROFILE INFO BANNER
# -------------------------

if profile and profile.get('name'):
    st.info(
        f"👤 Personalized for: **{profile.get('name')}** "
        f"🎯 Goal: **{profile.get('goal', 'General Fitness')}** "
        f"🏃 Activity Level: **{profile.get('activity_level', 'Moderate')}**"
    )
else:
    st.warning("⚠️ Profile metrics not configured yet. Go to the Profile page to sync personalized AI recommendations.")

# -------------------------
# UPLOAD + PREVIEW LAYOUT
# -------------------------

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown('<div class="section-title">📤 Upload Food Image</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    source = st.radio("Image source", ["📁 Upload", "📷 Camera"], horizontal=True, label_visibility="collapsed")
    if source == "📷 Camera":
        uploaded_file = st.camera_input("Take a photo of your meal")
    else:
        uploaded_file = st.file_uploader("Upload Food Image", type=["jpg", "jpeg", "png", "webp"])
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="section-title">🖼️ Preview</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Food Image", width="stretch")
    else:
        st.info("Upload a food image to preview it here.")
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# ANALYZE BUTTON + RESULTS
# -------------------------

if uploaded_file is not None:

    image = Image.open(uploaded_file)

    if st.button("🚀 Analyze Food"):

        with st.spinner("AI is analyzing your meal..."):

            prompt = f"""
            Analyze this food image. Identify every item on the plate and estimate
            the portion sizes you can see, then estimate the totals for the whole plate.
            If the image does not contain food, set food_name to "No food detected"
            and every number to 0.

            Return ONLY valid JSON with no markdown, no explanations, just the JSON object:

            {{
             "food_name": "short name of the dish/items",
             "portion": "estimated portion, e.g. 1 bowl (~250 g)",
             "calories": 0,
             "protein": 0,
             "carbs": 0,
             "fat": 0,
             "confidence": "low | medium | high",
             "advice": "1-2 sentences tailored to the user's goal"
            }}

            User Goal: {profile.get('goal', 'General Fitness')}
            User Age: {profile.get('age', 'Unknown')}
            User Gender: {profile.get('gender', 'Unknown')}
            Activity Level: {profile.get('activity_level', 'Moderate')}
            """

            try:
                response_text = generate(prompt, image=image, max_tokens=1024)
            except AIError as e:
                st.error(f"⚠️ {e}")
                st.stop()

        # -------------------------
        # DISPLAY RESULTS
        # -------------------------

        st.markdown('<div class="section-title">📊 AI Nutrition Analysis</div>', unsafe_allow_html=True)
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)

        try:
            raw_text = response_text
            result = extract_json(raw_text)

            food_name  = result.get("food_name", "Unknown Food")
            portion    = result.get("portion", "")
            calories   = int(float(result.get("calories", 0) or 0))
            protein    = int(float(result.get("protein", 0) or 0))
            carbs      = int(float(result.get("carbs", 0) or 0))
            fat        = int(float(result.get("fat", 0) or 0))
            confidence = result.get("confidence", "")
            advice     = result.get("advice", "")

            if calories == 0 and "no food" in food_name.lower():
                st.warning("No food detected in this image. Try a clearer photo of your meal.")
                st.stop()

            # Metric cards
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.metric("🔥 Calories", calories)
            with c2: st.metric("💪 Protein",  f"{protein} g")
            with c3: st.metric("🥖 Carbs",    f"{carbs} g")
            with c4: st.metric("🧈 Fat",      f"{fat} g")

            st.markdown("---")
            st.subheader("🍽 Food Detected")
            st.write(food_name + (f" — {portion}" if portion else ""))
            if confidence:
                st.caption(f"Estimate confidence: {confidence}. Values are AI estimates from a photo, not lab measurements.")

            if advice:
                st.info(advice)

            # Save to nutrition tracker and history
            add_nutrition(username, calories, protein)

            save_history_item(username, {
                "type":      "Food Scan",
                "food_name": food_name,
                "calories":  calories,
                "protein":   protein,
                "carbs":     carbs,
                "fat":       fat,
                "result":    raw_text,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            st.success("Food analysis completed and added to today's nutrition!")

        except Exception as e:

            # Fallback: show raw text if JSON parsing fails
            st.write(response_text)

            save_history_item(username, {
                "type":      "Food Scan",
                "result":    response_text,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            st.warning("Nutrition values could not be extracted automatically.")
            st.caption(f"Details: {e}")

        st.markdown('</div>', unsafe_allow_html=True)