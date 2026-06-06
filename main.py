import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# -------------------------
# PAGE CONFIG (must be first)
# -------------------------
st.set_page_config(
    page_title="AI Health Assistant",
    page_icon="💪",
    layout="wide"
)
# -------------------------
# STEP 2: INTERCEPT TOKEN FROM GOOGLE
# By the time we reach here, the JS above has already
# converted the hash fragment into a query param.
# -------------------------
query_params = st.query_params
if "access_token" in query_params and "username" not in st.session_state:
    access_token = query_params.get("access_token")
    import urllib.request
    import json

    try:
        url = f"https://www.googleapis.com/oauth2/v3/tokeninfo?access_token={access_token}"
        with urllib.request.urlopen(url) as response:
            token_data = json.loads(response.read().decode())

        email = token_data.get("email")
        name = token_data.get("name", email.split("@")[0] if email else "User")

        if email:
            sanitized_username = email.replace("@", "_at_").replace(".", "_")
            st.session_state["username"] = sanitized_username
            st.session_state["name"] = name
            st.session_state["email"] = email
            os.makedirs(f"data/users/{sanitized_username}", exist_ok=True)
            st.query_params.clear()
            # NO st.rerun() here — let the page continue naturally
            
    except Exception as e:
        st.error(f"Google login failed: {str(e)}")
        st.query_params.clear()
        st.stop()
# -------------------------
# STEP 3: AUTH GATE
# If still not logged in, show login/signup page
# -------------------------
if "username" not in st.session_state or not st.session_state["username"]:

    from auth import show_auth_page

    username = show_auth_page()

    if username:
        st.session_state["username"] = username
        st.rerun()

    else:
        # -------------------------
        # GOOGLE SIGN IN BUTTON
        # -------------------------
        client_id = os.getenv("GOOGLE_CLIENT_ID")
        redirect_uri = "http://localhost:8501/static/redirect.html"

        google_oauth_url = (
            f"https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={client_id}"
            f"&redirect_uri={redirect_uri}"
            f"&response_type=token"
            f"&scope=email%20profile"
        )

        st.markdown(
            "<p style='text-align:center; color:#9CA3AF; margin-top:20px;'>— OR —</p>",
            unsafe_allow_html=True
        )

        col_left, col_mid, col_right = st.columns([1, 1.5, 1])

        with col_mid:
            st.markdown(f"""
                <a href="{google_oauth_url}" target="_self" style="text-decoration: none;">
                    <div style="
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        background-color: white;
                        color: #3c4043;
                        border-radius: 8px;
                        padding: 12px 16px;
                        font-family: 'Google Sans', Roboto, Arial, sans-serif;
                        font-weight: 500;
                        font-size: 15px;
                        border: 1px solid #dadce0;
                        box-shadow: 0 1px 2px 0 rgba(60,64,67,0.3);
                        cursor: pointer;
                        width: 100%;
                        text-align: center;
                    ">
                        <svg version="1.1" xmlns="http://www.w3.org/2000/svg" width="18px" height="18px" viewBox="0 0 48 48" style="margin-right: 12px;">
                            <g>
                                <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
                                <path fill="#4285F4" d="M46.5 24c0-1.55-.15-3.24-.47-4.77H24v9.03h12.75c-.55 2.97-2.22 5.5-4.75 7.19l7.4 5.73C43.69 37.12 46.5 31.25 46.5 24z"/>
                                <path fill="#FBBC05" d="M10.54 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.98-6.19z"/>
                                <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.4-5.73c-2.11 1.42-4.81 2.3-8.49 2.3-6.26 0-11.57-4.22-13.46-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
                            </g>
                        </svg>
                        Sign in with Google
                    </div>
                </a>
            """, unsafe_allow_html=True)

    st.stop()

# -------------------------
# USER IS LOGGED IN FROM HERE
# -------------------------
from auth import logout, get_current_user
from utils.chat_memory import load_chat, save_chat
from ai.chatbot import get_ai_response
from ai.context import load_profile, load_history
from ai.prompts import build_health_prompt

username = get_current_user()

# -------------------------
# SIDEBAR
# -------------------------
with st.sidebar:

    st.title("💪 Health.io")
    st.write("Your personal AI health assistant for fitness, nutrition, skincare & more.")
    st.divider()
    st.caption(f"Logged in as: **{username}**")
    st.divider()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        save_chat(username, [])
        st.rerun()

    if st.button("🚪 Logout"):
        logout()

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