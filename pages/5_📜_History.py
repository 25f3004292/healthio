import streamlit as st
from utils.history_utils import load_history

st.title("📜 User History")

history = load_history()

if len(history) == 0:
    st.info("No history found.")

else:

    for item in reversed(history):

        st.subheader(f"📝 {item['type']}")

        # -------------------------
        # BMI HISTORY
        # -------------------------
        if item["type"] == "BMI":

            st.write(f"⚖️ Weight: {item['weight']} kg")
            st.write(f"📏 Height: {item['height']} cm")
            st.write(f"💪 BMI: {item['bmi']}")

        # -------------------------
        # FOOD SCAN HISTORY
        # -------------------------
        elif item["type"] == "Food Scan":

            st.write(item["result"])

        # -------------------------
        # SKIN SCAN HISTORY
        # -------------------------
        elif item["type"] == "Skin Scan":

            st.write(item["result"])

        # Timestamp
        st.caption(f"🕒 {item['timestamp']}")

        st.divider()