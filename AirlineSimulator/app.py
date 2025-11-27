# app.py
import os
import sys
from datetime import datetime, timedelta

# ensure core package is importable when running from project root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import altair as alt

from core.schedule_manager import ScheduleManager
from core.weather import ClearWeather, FoggyWeather, RainyWeather
from core.emergency import MedicalEmergency, TechnicalEmergency
from core.delay_strategy import (
    WeatherDelayStrategy,
    EmergencyDelayStrategy,
    LoadDelayStrategy,
    BaggageDelayStrategy,
    CompositeDelayStrategy,
)
from core.file_handler import FileHandler

# ----------------- PAGE CONFIG -----------------
st.set_page_config(page_title="Airline Flight Operations & Delay Manager", layout="wide")

# ----------------- STYLES (dark glass look + neon buttons) -----------------
st.markdown(
    """
    <style>
      html, body, [class*="stApp"] {
        background: radial-gradient(circle at top left, #243B55 0%, #050814 40%, #000000 100%);
        color: #E9F1FF;
      }
      .main-title {
        font-size: 36px;
        font-weight: 900;
        color: #2EA3FF;
        text-align: center;
        margin-bottom: 4px;
      }
      .subtitle {
        text-align: center;
        color: #9EC8FF;
        font-size: 14px;
        margin-bottom: 18px;
      }
      .glass-card {
        background: rgba(18,24,38,0.75);
        border-radius: 12px;
        padding: 16px;
        border: 1px solid rgba(255,255,255,0.06);
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
      }
      .metric-card {
        background: rgba(232,242,255,0.92);
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        color: #051524;
      }
      /* Sidebar */
      section[data-testid="stSidebar"] {
        background: rgba(10,12,20,0.75);
        backdrop-filter: blur(10px);
        padding: 22px;
      }
      section[data-testid="stSidebar"] .stButton>button {
        border-radius: 999px;
      }
      .stAlert {
        border-radius: 10px;
      }

      /* === NEON BUTTON STYLE (applies to all Streamlit buttons) === */
      .stButton>button {
        background: linear-gradient(90deg, #00E5FF 0%, #7C4DFF 50%, #FF6EC7 100%);
        color: white;
        border: none;
        padding: 10px 18px;
        font-weight: 800;
        letter-spacing: 0.2px;
        box-shadow:
            0 6px 18px rgba(124,77,255,0.18),
            0 0 22px rgba(0,229,255,0.07),
            inset 0 -2px 6px rgba(0,0,0,0.15);
        transition: transform 0.14s cubic-bezier(.2,.9,.2,1), box-shadow 0.14s ease, filter 0.14s ease;
        -webkit-transition: transform 0.14s cubic-bezier(.2,.9,.2,1), box-shadow 0.14s ease, filter 0.14s ease;
        border-radius: 999px;
        cursor: pointer;
      }

      .stButton>button:hover {
        transform: translateY(-6px) scale(1.03);
        box-shadow:
            0 14px 36px rgba(124,77,255,0.26),
            0 0 36px rgba(0,229,255,0.18),
            inset 0 -3px 8px rgba(0,0,0,0.18);
        filter: saturate(1.06) brightness(1.03);
      }

      .stButton>button:active {
        transform: translateY(-2px) scale(0.995);
        box-shadow:
            0 8px 26px rgba(124,77,255,0.22),
            0 0 20px rgba(0,229,255,0.12);
      }

      .stButton>button:focus {
        outline: none;
        box-shadow:
            0 16px 44px rgba(124,77,255,0.28),
            0 0 44px rgba(0,229,255,0.22);
      }

      /* Improve look of select boxes in sidebar (slightly larger font) */
      section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
        font-size: 15px;
      }

    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------- MANAGER INIT -----------------
@st.cache_resource
def init_manager():
    m = ScheduleManager()
    m.load_from_files()
    return m

manager = init_manager()

# ----------------- SIMULATED TIME -----------------
if "sim_time" not in st.session_state:
    # start at 06:00 for demo
    st.session_state.sim_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)

def sim_time_str():
    return st.session_state.sim_time.strftime("%H:%M")

# ----------------- SIDEBAR CONTROLS -----------------
with st.sidebar:
    st.markdown("## Controls")
    st.write(f"Simulated time: **{sim_time_str()}**")
    if st.button("Advance +15 min"):
        st.session_state.sim_time += timedelta(minutes=15)
    if st.button("Advance +1 hr"):
        st.session_state.sim_time += timedelta(hours=1)
    if st.button("Reset Time"):
        st.session_state.sim_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)

    st.markdown("---")
    st.markdown("### Select Flight")
    flight_ids = list(manager.flights.keys())
    if not flight_ids:
        st.warning("No flights found in data/ — add flights.csv")
        st.stop()
    selected_flight = st.selectbox("Flight", flight_ids)

    st.markdown("---")
    st.markdown("### Simulate Conditions")
    weather_choice = st.selectbox("Weather", ["Clear", "Fog", "Rain"])
    emergency_choice = st.selectbox("Emergency", ["None", "Medical", "Technical"])
    load_delay_chk = st.checkbox("Consider passenger load", value=True)
    baggage_delay_chk = st.checkbox("Consider baggage delay", value=False)

    st.markdown("---")
    st.markdown("### Assign / Resources")
    pilot_ids = ["Skip"] + list(manager.pilots.keys())
    pilot_choice = st.selectbox("Assign Pilot", pilot_ids)
    if st.button("Assign Pilot"):
        if pilot_choice != "Skip":
            try:
                # Uses schedule_manager.assign_pilot (which checks availability)
                manager.assign_pilot(selected_flight, pilot_choice)
                st.success(f"Pilot {pilot_choice} assigned to {selected_flight}")
            except Exception as e:
                st.error(str(e))

    if st.button("Assign Gate & Runway"):
        try:
            g = manager.assign_gate(selected_flight)
            r = manager.assign_runway(selected_flight)
            if g and r:
                st.success(f"Assigned Gate {g} and Runway {r}")
            else:
                st.error("No gate or runway available!")
        except Exception as e:
            st.error(str(e))

    st.markdown("---")
    st.markdown("### Export")
    if st.button("Export Schedule CSV"):
        # Prefer manager.export_schedule if present; fallback to FileHandler.export_schedule_csv
        out = os.path.join(os.path.dirname(__file__), "schedule_export.csv")
        try:
            # manager.export_schedule may call a missing write method in older backends;
            # attempt to call, but if missing, build rows and use FileHandler.export_schedule_csv
            try:
                manager.export_schedule(out)
                st.success(f"Exported schedule to {out}")
            except Exception:
                # build rows
                rows = []
                fieldnames = ["flight_no","origin","destination","departure","final_departure","arrival","pilot","gate","runway","total_delay"]
                for f in manager.flights.values():
                    rows.append({
                        "flight_no": f.flight_no,
                        "origin": f.origin,
                        "destination": f.destination,
                        "departure": f.departure_time,
                        "final_departure": f.final_departure_time(),
                        "arrival": f.arrival_time(),
                        "pilot": f.pilot_id or "-",
                        "gate": f.gate_no or "-",
                        "runway": f.runway_no or "-",
                        "total_delay": f.total_delay
                    })
                # FileHandler provides export_schedule_csv(path, rows, fieldnames)
                try:
                    FileHandler.export_schedule_csv(out, rows, fieldnames)
                    st.success(f"Exported schedule to {out}")
                except Exception as ee:
                    # fallback: save generic CSV via save_csv if exists
                    try:
                        FileHandler.save_csv("schedule_export.csv", rows, fieldnames)
                        st.success("Exported schedule to data/schedule_export.csv")
                    except Exception as eee:
                        st.error("Export failed: " + str(eee))
        except Exception as e:
            st.error(str(e))

# ----------------- PAGE HEADER -----------------
st.markdown('<div class="main-title">✈️ Airline Flight Operations & Delay Manager</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Glassmorphism dashboard for real-time scheduling, delay simulation & emergency handling</div>', unsafe_allow_html=True)

# ----------------- CONFLICTS -----------------
# keep using manager.detect_conflicts() if provided
conflicts = []
try:
    conflicts = manager.detect_conflicts()
except Exception:
    # if not implemented, leave empty
    conflicts = []

if conflicts:
    st.error("Conflicts detected:")
    for c in conflicts:
        st.write(f"- {c}")
else:
    st.success("No conflicts detected")

# ----------------- BUILD STRATEGIES (UI-side objects) -----------------
strategies = []
if weather_choice == "Clear":
    strategies.append(WeatherDelayStrategy(ClearWeather()))
elif weather_choice == "Fog":
    strategies.append(WeatherDelayStrategy(FoggyWeather()))
else:
    strategies.append(WeatherDelayStrategy(RainyWeather()))

if emergency_choice == "Medical":
    strategies.append(EmergencyDelayStrategy(MedicalEmergency()))
elif emergency_choice == "Technical":
    strategies.append(EmergencyDelayStrategy(TechnicalEmergency()))

if load_delay_chk:
    strategies.append(LoadDelayStrategy())
if baggage_delay_chk:
    strategies.append(BaggageDelayStrategy())

# ----------------- Simulate action -----------------
col1, col2 = st.columns([1, 3])
with col1:
    if st.button("Simulate Delay for Selected Flight"):
        try:
            # Build composite strategy (backend expects a DelayStrategy instance)
            composite = CompositeDelayStrategy(strategies)

            # Compute per-strategy breakdown locally (so UI shows the categories)
            breakdown = {"WeatherDelay": 0, "EmergencyDelay": 0, "LoadDelay": 0, "BaggageDelay": 0}
            for s in strategies:
                # map class to friendly key
                cls = s.__class__.__name__
                minutes = int(s.calculate_delay(manager.flights[selected_flight]))
                if cls == "WeatherDelayStrategy":
                    breakdown["WeatherDelay"] += minutes
                elif cls == "EmergencyDelayStrategy":
                    breakdown["EmergencyDelay"] += minutes
                elif cls == "LoadDelayStrategy":
                    breakdown["LoadDelay"] += minutes
                elif cls == "BaggageDelayStrategy":
                    breakdown["BaggageDelay"] += minutes
                else:
                    # unknown -> ignore or accumulate under BaseDelay
                    pass

            # Apply the composite strategy through manager (this updates flight.extra_delay)
            added = manager.apply_delay_strategy(selected_flight, composite)

            # Save breakdown into flight for UI/chart use
            try:
                flight_obj = manager.flights[selected_flight]
                # store last breakdown (overwrite)
                flight_obj.last_delay_breakdown = breakdown
            except Exception:
                pass

            st.success(f"Delay applied (total {added} min)")
            st.write("Breakdown:", breakdown)
        except Exception as e:
            st.error(str(e))
with col2:
    st.markdown("Uses Strategy + Composite patterns. Delay breakdown saved on each flight.")

# ----------------- Selected Flight Summary (use manager.get_flight_summary) -----------------
st.markdown("### Selected Flight Overview")
try:
    summary = manager.get_flight_summary(selected_flight)
except Exception:
    # fallback if not implemented
    f = manager.flights[selected_flight]
    summary = {
        "Flight": f.flight_no,
        "Route": f"{f.origin} → {f.destination}",
        "Departure": f.departure_time,
        "Pilot": f.pilot_id or "Not Assigned",
        "Gate": f.gate_no or "Not Assigned",
        "Runway": f.runway_no or "Not Assigned",
        "Total Delay (min)": f.total_delay,
        "Final Departure": f.final_departure_time(),
        "Status": getattr(f, "status", "Scheduled")
    }

# metric row
m1, m2, m3, m4 = st.columns(4)
m1.markdown(f'<div class="metric-card"><div style="font-weight:700">Flight</div><div style="font-size:18px">{summary.get("Flight","-")}</div></div>', unsafe_allow_html=True)
m2.markdown(f'<div class="metric-card"><div style="font-weight:700">Departure</div><div style="font-size:18px">{summary.get("Departure","-")}</div></div>', unsafe_allow_html=True)
m3.markdown(f'<div class="metric-card"><div style="font-weight:700">Total Delay (min)</div><div style="font-size:18px">{summary.get("Total Delay (min)","0")}</div></div>', unsafe_allow_html=True)
m4.markdown(f'<div class="metric-card"><div style="font-weight:700">Final Departure</div><div style="font-size:18px">{summary.get("Final Departure",summary.get("Final Departure","-"))}</div></div>', unsafe_allow_html=True)

st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
st.json(summary)
st.markdown("</div>", unsafe_allow_html=True)

# ----------------- Full schedule table -----------------
st.markdown("### Complete Flight Schedule")

# Build rows using manager.flights so we include breakdown columns when present
rows = []
for f in manager.flights.values():
    # get breakdown dict if present
    bd = getattr(f, "last_delay_breakdown", {}) or {}
    rows.append({
        "Flight": f.flight_no,
        "Origin": f.origin,
        "Destination": f.destination,
        "Departure": f.departure_time,
        "Final Departure": f.final_departure_time(),
        "Arrival": f.arrival_time(),
        "Passengers": f.passengers,
        "Pilot": f.pilot_id or "-",
        "Gate": f.gate_no or "-",
        "Runway": f.runway_no or "-",
        # ensure per-category columns
        "WeatherDelay": bd.get("WeatherDelay", 0),
        "EmergencyDelay": bd.get("EmergencyDelay", 0),
        "LoadDelay": bd.get("LoadDelay", 0),
        "BaggageDelay": bd.get("BaggageDelay", 0),
        "BaseDelay": f.base_delay,
        "Delay (min)": f.total_delay,
    })

df = pd.DataFrame(rows)
if df.empty:
    st.info("No flights available")
else:
    st.dataframe(df, width="stretch", height=340)

# ----------------- Stacked Delay Breakdown chart -----------------
st.markdown("### Delay Breakdown (Stacked)")
if not df.empty:
    # melt into long form
    plot_df = df.melt(id_vars=["Flight"], value_vars=["WeatherDelay", "EmergencyDelay", "LoadDelay", "BaggageDelay", "BaseDelay"],
                      var_name="Category", value_name="Minutes")
    plot_df["CategoryLabel"] = plot_df["Category"].map({
        "WeatherDelay": "Weather",
        "EmergencyDelay": "Emergency",
        "LoadDelay": "Load",
        "BaggageDelay": "Baggage",
        "BaseDelay": "Base"
    })
    color_scale = alt.Scale(domain=["Weather", "Emergency", "Load", "Baggage", "Base"],
                            range=["#4DA3FF", "#FF6B6B", "#FFD54F", "#A1887F", "#9C27B0"])
    stacked = alt.Chart(plot_df).mark_bar().encode(
        x=alt.X("Flight:N", sort=None),
        y=alt.Y("sum(Minutes):Q", title="Minutes"),
        color=alt.Color("CategoryLabel:N", scale=color_scale, title="Delay Source"),
        tooltip=["Flight", "CategoryLabel", "Minutes"]
    ).properties(height=320)
    st.altair_chart(stacked, use_container_width=True)
else:
    st.info("No flights to plot")

# ----------------- Gantt-ish timeline -----------------
st.markdown("### Timeline (Gantt-like)")
if not df.empty:
    def time_to_min(t):
        h, m = map(int, t.split(":"))
        return h * 60 + m
    gantt = []
    for _, r in df.iterrows():
        start = time_to_min(r["Departure"])
        # base slot 30 min plus delays as visual duration
        duration = 30 + int(r["Delay (min)"])
        gantt.append({"Flight": r["Flight"], "StartMin": start, "EndMin": start + duration})
    gdf = pd.DataFrame(gantt)
    chart = alt.Chart(gdf).mark_bar().encode(
        x=alt.X('StartMin:Q', axis=alt.Axis(title='Minutes from 00:00')),
        x2='EndMin:Q',
        y=alt.Y('Flight:N', sort='-x'),
        color=alt.Color('Flight:N', legend=None)
    ).properties(height=400)
    st.altair_chart(chart, use_container_width=True)
else:
    st.write("No timeline data")

# ----------------- Logs -----------------
st.markdown("### Recent Operations Log")
log_path = getattr(FileHandler, "LOG_PATH", os.path.join(os.path.dirname(__file__), "logs.txt"))
if os.path.exists(log_path):
    with open(log_path, "r", encoding="utf-8") as f:
        lines = f.readlines()[-12:]
        for line in lines:
            st.text(line.strip())
else:
    st.info("No logs yet.")









