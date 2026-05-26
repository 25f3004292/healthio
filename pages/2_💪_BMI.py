import streamlit as st
from utils.history_utils import save_history 

st.title("BMI Calculator")

st.set_page_config(
    page_title="Health.io",
    page_icon="💪",
    layout="wide"
)

weight = st.number_input("Enter weight in kg")
height = st.number_input("Enter height in meters")

if st.button("Calculate BMI"):
    if height > 0:
        bmi = weight / (height ** 2)
        st.success(f"Your BMI is: {bmi:.2f}")
        if bmi < 18.5:
            st.warning("You are underweight.")
        elif 18.5 <= bmi < 24.9:
            st.success("You have a normal weight.")
        elif 25 <= bmi < 29.9:
            st.warning("You are overweight.")
        else:
            st.error("You are obese.")

        save_history({
            "type": "BMI",
            "weight": weight,
            "height": height,
            "bmi": round(bmi, 2)
})