import streamlit as st

from auth import get_current_user
from utils.chat_memory import load_chat, save_chat
from ai.chatbot import get_ai_response
from ai.context import load_profile, load_history
from ai.prompts import build_health_prompt

username = get_current_user()

st.caption("⚕️ Health.io offers general wellness guidance, not medical advice.")

with st.sidebar:
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        save_chat(username, [])
        st.rerun()

# -------------------------
# LOAD DATA (user-scoped)
# -------------------------
profile = load_profile(username)
history = load_history(username)

# -------------------------
# TITLE
# -------------------------
st.title("💪 AI Health Assistant")

# -------------------------
# WELCOME
# -------------------------
if profile and profile.get("name"):
    st.success(f"""
        Welcome back, {profile.get('name')} 👋
        Goal: {profile.get('goal', 'Not set yet')}
    """)
else:
    st.warning("👋 Welcome! Please complete your profile to get personalized health advice.")

# -------------------------
# LOAD CHAT MEMORY (user-scoped)
# -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = load_chat(username)

# -------------------------
# DISPLAY CHAT
# -------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -------------------------
# CHAT INPUT
# -------------------------
user_input = st.chat_input("Ask anything about fitness, nutrition, skincare...")

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})
    save_chat(username, st.session_state.messages)

    with st.chat_message("user"):
        st.markdown(user_input)

    final_prompt = build_health_prompt(user_input, profile, history)

    with st.spinner("Thinking..."):
        ai_response = get_ai_response(final_prompt)

    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    save_chat(username, st.session_state.messages)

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

st.download_button(
    label="📥 Download Chat",
    data=chat_text,
    file_name="health_chat.txt",
    mime="text/plain"
)