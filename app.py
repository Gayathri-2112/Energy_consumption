import streamlit as st
import pandas as pd
import joblib
import datetime

# App configuration
st.set_page_config(page_title="🏠 Smart Energy Estimator", layout="centered")
st.title("🏠 Smart Energy Consumption Estimator")

# Load model
model = joblib.load("Random_forest_model (2).pkl")

# Expected feature order
model_columns = [
    'num_occupants', 'house_size_sqft', 'monthly_income', 'outside_temp_celsius',
    'year', 'month', 'day', 'season',
    'heating_type_Electric', 'heating_type_Gas', 'heating_type_None',
    'cooling_type_AC', 'cooling_type_Fan', 'cooling_type_None',
    'manual_override_Y', 'manual_override_N', 'is_weekend', 'temp_above_avg',
    'income_per_person', 'square_feet_per_person', 'high_income_flag',
    'low_temp_flag', 'season_spring', 'season_summer', 'season_fall',
    'season_winter', 'day_of_week_0', 'day_of_week_6', 'energy_star_home'
]

# Section 1: Household details
with st.expander("📋 Household & Environment Details", expanded=True):
    col1, col2 = st.columns(2)

    with col1:
        num_occupants = st.slider("👨‍👩‍👧 Number of Occupants", 1, 10, 3)
        house_size_sqft = st.number_input("📏 House Size (sqft)", 100, 5000, 1500, step=50)
        monthly_income = st.number_input("💰 Monthly Income", 1000, 200000, 30000, step=500)

    with col2:
        outside_temp_celsius = st.slider("🌡 Outside Temperature (°C)", -30.0, 50.0, 24.0)
        year = st.selectbox("📆 Year", [2024, 2025, 2026])
        month = st.selectbox("📅 Month", list(range(1, 13)))
        day = st.selectbox("📅 Day", list(range(1, 32)))

# Derived date fields
try:
    date_obj = datetime.date(year, month, day)
    day_of_week = date_obj.weekday()
    is_weekend = int(day_of_week >= 5)
except:
    st.error("Invalid date selected!")
    st.stop()

# Season mapping
month_to_season = {
    12: 'winter', 1: 'winter', 2: 'winter',
    3: 'spring', 4: 'spring', 5: 'spring',
    6: 'summer', 7: 'summer', 8: 'summer',
    9: 'fall', 10: 'fall', 11: 'fall'
}
season_label = month_to_season[month]

# Section 2: System Config
with st.expander("⚙️ System Configuration", expanded=True):
    col3, col4 = st.columns(2)
    with col3:
        heating_type = st.radio("🔥 Heating Type", ["Electric", "Gas", "None"], horizontal=True)
        cooling_type = st.radio("❄ Cooling Type", ["AC", "Fan", "None"], horizontal=True)
    with col4:
        manual_override = st.selectbox("🛠 Manual Override Active?", ["Yes", "No"])
        energy_star_home = st.toggle("🏅 Energy Star Certified Home")

# Derived features
temp_above_avg = int(outside_temp_celsius > 22)
income_per_person = monthly_income / num_occupants
square_feet_per_person = house_size_sqft / num_occupants
high_income_flag = int(monthly_income > 40000)
low_temp_flag = int(outside_temp_celsius < 15)

# Build input data
input_data = {
    'num_occupants': num_occupants,
    'house_size_sqft': house_size_sqft,
    'monthly_income': monthly_income,
    'outside_temp_celsius': outside_temp_celsius,
    'year': year,
    'month': month,
    'day': day,
    'season': {'spring': 2, 'summer': 3, 'fall': 4, 'winter': 1}[season_label],
    'heating_type_Electric': int(heating_type == "Electric"),
    'heating_type_Gas': int(heating_type == "Gas"),
    'heating_type_None': int(heating_type == "None"),
    'cooling_type_AC': int(cooling_type == "AC"),
    'cooling_type_Fan': int(cooling_type == "Fan"),
    'cooling_type_None': int(cooling_type == "None"),
    'manual_override_Y': int(manual_override == "Yes"),
    'manual_override_N': int(manual_override == "No"),
    'is_weekend': is_weekend,
    'temp_above_avg': temp_above_avg,
    'income_per_person': income_per_person,
    'square_feet_per_person': square_feet_per_person,
    'high_income_flag': high_income_flag,
    'low_temp_flag': low_temp_flag,
    'season_spring': int(season_label == "spring"),
    'season_summer': int(season_label == "summer"),
    'season_fall': int(season_label == "fall"),
    'season_winter': int(season_label == "winter"),
    'day_of_week_0': int(day_of_week == 0),
    'day_of_week_6': int(day_of_week == 6),
    'energy_star_home': int(energy_star_home)
}

input_df = pd.DataFrame([input_data])[model_columns]

# Predict and Display
if st.button("🔮 Predict Energy Consumption"):
    prediction = model.predict(input_df)[0]

    st.subheader("📊 Prediction Result")
    st.success(f"⚡ Estimated Consumption: **{prediction:.2f} kWh**")

    # Optional: Add category label
    if prediction < 20:
        st.info("🟢 **Low usage** – Efficient household")
    elif prediction < 40:
        st.warning("🟡 **Moderate usage** – Typical range")
    else:
        st.error("🔴 **High usage** – Consider efficiency upgrades")
