import streamlit as st
from utils.history_utils import load_history

history = load_history()

bmi_history = [
    item for item in history
    if item.get("type") == "BMI"
]

skin_history = [
    item for item in history
    if item.get("type") == "Skin Scan"
]

food_history = [
    item for item in history
    if item.get("type") == "Food Scan"
]

tab1, tab2, tab3 = st.tabs([
    "📏 BMI History",
    "🧴 Skin Scans",
    "🍎 Food Scans"
])

with tab1:

    for item in reversed(bmi_history):

        st.container(border=True)

        st.write(item)

with tab2:

    for item in reversed(skin_history):

        st.container(border=True)

        st.markdown(item["result"])

with tab3:

    for item in reversed(food_history):

        st.container(border=True)

        st.markdown(item["result"])