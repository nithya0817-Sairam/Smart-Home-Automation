import streamlit as st
import pandas as pd
import random
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

# --- BLOCK 1: PAGE SETUP & CUSTOM STYLING ---
st.set_page_config(page_title="Smart Home Digital Twin", page_icon="🏠", layout="wide")

st.markdown("""
<style>
    .hero-banner {
        background: linear-gradient(90deg, #0f766e, #2563eb);
        padding: 20px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .kpi-box {
        padding: 16px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 10px rgba(0,0,0,0.12);
    }
    .bg-temp  { background: linear-gradient(135deg, #f97316, #dc2626); }
    .bg-light { background: linear-gradient(135deg, #eab308, #d97706); }
    .bg-pwr   { background: linear-gradient(135deg, #10b981, #047857); }
    .bg-sec   { background: linear-gradient(135deg, #3b82f6, #4338ca); }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-banner">
    <h1>🏠 Smart Home Automation Digital Twin</h1>
    <p>Real-Time Room Telemetry • Automated HVAC & Lighting Control • Energy Analytics</p>
</div>
""", unsafe_allow_html=True)

# --- BLOCK 2: SIDEBAR CONTROLS & AUTOMATION MODES ---
st.sidebar.header("🎛️ Home Twin Controls")
auto_refresh = st.sidebar.toggle("🔄 Live Sensor Stream (3s)", value=True)
home_mode = st.sidebar.selectbox("🏡 Occupancy Mode", ["Home (Occupied)", "Away (Eco Mode)", "Night (Sleep Mode)"])
target_temp = st.sidebar.slider("❄️ Thermostat Setpoint (°C)", 18.0, 28.0, 23.0, step=0.5)
manual_override = st.sidebar.checkbox("🛠️ Manual Actuator Override")

if manual_override:
    ac_on = st.sidebar.toggle("Air Conditioner (HVAC)", value=True)
    lights_on = st.sidebar.toggle("Smart LED Lights", value=True)
    door_locked = st.sidebar.toggle("Smart Front Door Lock", value=True)

if auto_refresh:
    st_autorefresh(interval=3000, key="smart_home_refresh")

# --- BLOCK 3: SESSION STATE & IOT SENSOR SIMULATION ---
if "home_history" not in st.session_state:
    st.session_state.home_history = []

# Simulate physical room sensors based on selected occupancy mode
outdoor_temp = round(random.uniform(29.0, 36.0), 1)
indoor_temp = round(target_temp + random.uniform(-1.2, 2.8), 1)
ambient_lux = random.randint(80, 250) if home_mode == "Night (Sleep Mode)" else random.randint(200, 650)
motion_detected = False if home_mode == "Away (Eco Mode)" else random.choice([True, True, False])

# Autonomous Digital Twin Decision Rules (when manual override is OFF)
if not manual_override:
    if home_mode == "Away (Eco Mode)":
        ac_on = indoor_temp > 29.0          # Eco protection only
        lights_on = False                   # Save energy when away
        door_locked = True                  # Auto-lock security
    elif home_mode == "Night (Sleep Mode)":
        ac_on = indoor_temp > target_temp
        lights_on = False                   # Lights off at night
        door_locked = True
    else:  # Home (Occupied)
        ac_on = indoor_temp > (target_temp + 0.5)
        lights_on = ambient_lux < 350 and motion_detected
        door_locked = False

# Calculate live power consumption (kW) from active actuators
power_kw = 0.15  # Standby appliances (router, fridge)
if ac_on:
    power_kw += 1.65
if lights_on:
    power_kw += 0.25
power_kw = round(power_kw + random.uniform(-0.05, 0.05), 2)

now_time = datetime.now().strftime("%H:%M:%S")
st.session_state.home_history.append({
    "Time": now_time,
    "Indoor Temp (°C)": indoor_temp,
    "Outdoor Temp (°C)": outdoor_temp,
    "Light (lux)": ambient_lux,
    "Power (kW)": power_kw,
    "HVAC": "ON" if ac_on else "OFF",
    "Lights": "ON" if lights_on else "OFF"
})
st.session_state.home_history = st.session_state.home_history[-20:]
df = pd.DataFrame(st.session_state.home_history)

# --- BLOCK 4: LIVE KPI CARDS ---
k1, k2, k3, k4 = st.columns(4)
k1.markdown(f'<div class="kpi-box bg-temp"><h4>🌡️ Indoor Temp</h4><h2>{indoor_temp} °C</h2><small>Target: {target_temp} °C</small></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="kpi-box bg-light"><h4>💡 Ambient Light</h4><h2>{ambient_lux} lux</h2><small>Motion: {"Yes" if motion_detected else "No"}</small></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="kpi-box bg-pwr"><h4>⚡ Live Power</h4><h2>{power_kw} kW</h2><small>Mode: {home_mode.split()[0]}</small></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="kpi-box bg-sec"><h4>🔒 Front Door</h4><h2>{"LOCKED" if door_locked else "UNLOCKED"}</h2><small>Security Active</small></div>', unsafe_allow_html=True)

st.write("")

# --- BLOCK 5: SYNCHRONIZED ACTUATOR STATUS & ENERGY GAUGE ---
left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader("🔌 Synchronized Actuators")
    st.info(f"**❄️ Smart HVAC:** {'RUNNING (Cooling)' if ac_on else 'IDLE (Standby)'}")
    st.info(f"**💡 Smart LEDs:** {'ON (Dimmed 80%)' if lights_on else 'OFF (Energy Saving)'}")
    st.info(f"**🔐 Smart Lock:** {'ENGAGED' if door_locked else 'DISENGAGED'}")

    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=power_kw,
        title={"text": "⚡ Real-Time Load (kW)"},
        gauge={
            "axis": {"range": [0, 3.0]},
            "bar": {"color": "#2563eb"},
            "steps": [
                {"range": [0, 0.8], "color": "#bbf7d0"},
                {"range": [0.8, 1.8], "color": "#fef08a"},
                {"range": [1.8, 3.0], "color": "#fecaca"}
            ]
        }
    ))
    fig_gauge.update_layout(height=240, margin=dict(t=40, b=10, l=20, r=20))
    st.plotly_chart(fig_gauge, use_container_width=True)

with right_col:
    st.subheader("📈 Indoor vs. Outdoor Thermal & Power Trends")
    fig_temp = px.line(
        df, x="Time", y=["Indoor Temp (°C)", "Outdoor Temp (°C)"],
        markers=True, title="Thermal Envelope Synchronization (°C)",
        color_discrete_sequence=["#2563eb", "#f97316"]
    )
    fig_temp.update_layout(height=230, margin=dict(t=40, b=10, l=10, r=10))
    st.plotly_chart(fig_temp, use_container_width=True)

    fig_pwr = px.area(
        df, x="Time", y="Power (kW)",
        markers=True, title="Household Energy Consumption Stream (kW)",
        color_discrete_sequence=["#10b981"]
    )
    fig_pwr.update_layout(height=220, margin=dict(t=40, b=10, l=10, r=10))
    st.plotly_chart(fig_pwr, use_container_width=True)

# --- BLOCK 6: SMART ALERTS, HISTORY LOG & CSV EXPORT ---
if home_mode == "Away (Eco Mode)" and not door_locked:
    st.error("🚨 SECURITY ALERT: House is in Away Mode, but Front Door is UNLOCKED!")
elif power_kw > 1.8:
    st.warning("⚠️ ENERGY ALERT: High peak load detected (HVAC + Lighting active simultaneously).")
else:
    st.success("✅ Smart Home Digital Twin operating in optimal comfort & energy-saving state.")

with st.expander("📋 View Live Home Telemetry Log & Download CSV", expanded=True):
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Download Smart Home Log (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        "smart_home_digital_twin.csv",
        "text/csv"
    )