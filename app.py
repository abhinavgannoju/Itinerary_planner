import streamlit as st
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

# ==============================
# CONFIGURATION
# ==============================

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "models/gemini-2.5-flash"

client = genai.Client(api_key=API_KEY)

# ==============================
# AGENT 1: ITINERARY PLANNER
# ==============================

def itinerary_agent(destination, days):
    prompt = f"""
    You are a professional travel itinerary planner.

    Create a clear day-wise itinerary for:
    Destination: {destination}
    Duration: {days} days

    Include:
    - Places to visit
    - Activities
    - Approx time required
    - Travel tips

    Format neatly using bullet points.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ==============================
# AGENT 2: FOOD PLANNER
# ==============================

def food_agent(destination, food_pref, days):
    prompt = f"""
    You are a food travel expert.

    Suggest food plan for:
    Destination: {destination}
    Food preference: {food_pref}
    Duration: {days} days

    Include:
    - Breakfast, lunch, dinner
    - Local specialties
    - Approx cost per meal

    Present in a clean structured format.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ==============================
# AGENT 3: BUDGET PLANNER (META AGENT)
# ==============================

def budget_agent(itinerary_output, food_output, days):
    prompt = f"""
    You are a professional travel budget planner.

    Based on the following information:

    ITINERARY:
    {itinerary_output}

    FOOD PLAN:
    {food_output}

    Create a detailed travel budget for {days} days.

    Include:
    - Accommodation cost
    - Food cost
    - Local transport
    - Entry tickets
    - Miscellaneous expenses

    Provide:
    - Per day estimate
    - Total estimated budget

    Assume mid-range traveler in INR.

    Present clearly in table-style text.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ==============================
# STREAMLIT UI
# ==============================

st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Multi-Agent AI Travel Planner")
st.markdown("Powered by **Gemini 1.5 Flash**")

st.divider()

destination = st.text_input("📍 Enter Destination", placeholder="Example: Goa")
days = st.number_input("📅 Number of Days", min_value=1, max_value=15, value=3)

food_pref = st.selectbox(
    "🍽️ Food Preference",
    ["Vegetarian", "Non-Vegetarian", "Both"]
)

if st.button("🚀 Generate Travel Plan"):

    if destination.strip() == "":
        st.warning("Please enter destination")
    else:
        with st.spinner("AI agents are planning your trip... 🤖"):

            itinerary_output = itinerary_agent(destination, days)
            food_output = food_agent(destination, food_pref, days)
            budget_output = budget_agent(itinerary_output, food_output, days)

        st.success("Trip planned successfully!")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🧭 Itinerary Plan")
            st.write(itinerary_output)

            st.subheader("🍽️ Food Plan")
            st.write(food_output)

        with col2:
            st.subheader("💰 Budget Breakdown")
            st.write(budget_output)
