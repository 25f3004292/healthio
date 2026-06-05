import streamlit as st

from utils.chat_memory import load_chat, save_chat
from ai.chatbot import get_ai_response
from ai.context import load_profile, load_history
from ai.prompts import build_health_prompt

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="AI Health Assistant",
    page_icon="💪",
    layout="wide"
)
st.write("fuck you bitch you ain't gonna lose shit ")
# -------------------------
# SIDEBAR
# -------------------------
with st.sidebar:

    st.title("💪 Health.io")

    st.write(
        "Your personal AI health assistant for fitness, nutrition, skincare & more."
    )

    st.divider()

    # -------------------------
    # CLEAR CHAT BUTTON
    # -------------------------
    if st.button("🗑️ Clear Chat"):

        st.session_state.messages = []

        save_chat([])

        st.rerun()

# -------------------------
# LOAD DATA
# -------------------------
profile = load_profile()
history = load_history()

# -------------------------
# TITLE
# -------------------------
st.title("💪 AI Health Assistant")

# -------------------------
# WELCOME
# -------------------------
if profile:

    st.success(
        f"""
        Welcome back, {profile.get('name')} 👋
        Goal: {profile.get('goal')}
        """
    )

else:

    st.warning("Please complete your profile first.")

# -------------------------
# LOAD CHAT MEMORY
# -------------------------
if "messages" not in st.session_state:

    st.session_state.messages = load_chat()

# -------------------------
# DISPLAY CHAT
# -------------------------
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# -------------------------
# CHAT INPUT
# -------------------------
user_input = st.chat_input(
    "Ask anything about fitness, nutrition, skincare..."
)

# -------------------------
# USER MESSAGE
# -------------------------
if user_input:

    # Store user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # SAVE CHAT
    save_chat(st.session_state.messages)

    # Display user message
    with st.chat_message("user"):

        st.markdown(user_input)

    # -------------------------
    # BUILD PROMPT
    # -------------------------
    final_prompt = build_health_prompt(
        user_input,
        profile,
        history
    )

    # -------------------------
    # AI RESPONSE
    # -------------------------
    with st.spinner("Thinking..."):

        ai_response = get_ai_response(final_prompt)

    # Store AI response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response
    })

    # SAVE CHAT
    save_chat(st.session_state.messages)

    # Display AI response
    with st.chat_message("assistant"):

        st.markdown(ai_response)

# -------------------------
# CHAT EXPORT
# -------------------------
st.divider()

chat_text = ""

for message in st.session_state.messages:

    role = message["role"].upper()
    content = message["content"]

    chat_text += f"{role}:\n{content}\n\n"

# -------------------------
# DOWNLOAD BUTTON
# -------------------------
st.download_button(
    label="📥 Download Chat",
    data=chat_text,
    file_name="health_chat.txt",
    mime="text/plain"
)