import random
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comfort import add_reading, load_readings

st.set_page_config(page_title="Indoor Comfort Classifier", page_icon="🏠", layout="wide")
st.title("🏠 Indoor Comfort Classifier")
st.caption("Room-condition analysis using Java, Python and SQLite • No sensor required")

with st.sidebar:
    st.header("Add a room reading")
    st.caption("Use actual indoor instrument readings for MANUAL records.")
    with st.form("reading_form", clear_on_submit=True):
        temp = st.number_input("Temperature (°C)", min_value=-10.0, max_value=60.0, value=24.0, step=0.5)
        humidity = st.number_input("Relative humidity (%)", min_value=0.0, max_value=100.0, value=45.0, step=1.0)
        co2 = st.number_input("CO₂ (ppm)", min_value=0.0, max_value=10000.0, value=650.0, step=25.0)
        aqi = st.number_input("AQI (0–500)", min_value=0.0, max_value=500.0, value=35.0, step=1.0)
        source = st.selectbox("Data source", ["MANUAL", "SIMULATED"])
        submitted = st.form_submit_button("Save reading", use_container_width=True)
        if submitted:
            try:
                result = add_reading(temp, humidity, co2, aqi, source)
                st.success(f"Saved. Classification: {result}")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

    st.divider()
    st.subheader("Testing")
    if st.button("Generate 10 demo readings", use_container_width=True):
        for _ in range(10):
            add_reading(
                round(random.uniform(18, 32), 1),
                round(random.uniform(25, 75), 1),
                round(random.uniform(450, 1800), 0),
                round(random.uniform(5, 130), 0),
                "SIMULATED"
            )
        st.success("10 simulated records added.")
        st.rerun()
    if st.button("Refresh dashboard", use_container_width=True):
        st.rerun()
    st.caption("Auto-refresh: every 10 seconds")

st_autorefresh(interval=10_000, key="dashboard_refresh")

records = load_readings()
if not records:
    st.info("No readings yet. Add a manual reading in the sidebar or generate demo data to test the dashboard.")
    st.stop()

df = pd.DataFrame(records)
df["recorded_at"] = pd.to_datetime(df["recorded_at"], errors="coerce")
latest = df.iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Latest temperature", f"{latest.temperature:.1f} °C")
c2.metric("Latest humidity", f"{latest.humidity:.0f}%")
c3.metric("Latest CO₂", f"{latest.co2:.0f} ppm")
c4.metric("Latest AQI", f"{latest.aqi:.0f}")
c5.metric("Room classification", latest.comfort_label)

st.subheader("Latest room assessment")
if latest.comfort_label == "Comfortable":
    st.success("The latest entered conditions are within this prototype's comfortable range.")
elif latest.comfort_label == "Slightly Uncomfortable":
    st.warning("At least one value is outside the preferred band. Review the readings below.")
else:
    st.error("At least one value is outside the wider prototype limits. Check the room readings.")

st.caption(f"Latest record source: **{latest.source}** • {latest.recorded_at}")

st.subheader("Condition trends")
chart_df = df.sort_values("recorded_at")
left, right = st.columns(2)
with left:
    fig = px.line(chart_df, x="recorded_at", y="temperature", markers=True,
                  title="Temperature over time", labels={"recorded_at":"Time","temperature":"°C"})
    st.plotly_chart(fig, use_container_width=True)
    fig2 = px.line(chart_df, x="recorded_at", y="humidity", markers=True,
                   title="Humidity over time", labels={"recorded_at":"Time","humidity":"%"})
    st.plotly_chart(fig2, use_container_width=True)
with right:
    fig3 = px.line(chart_df, x="recorded_at", y="co2", markers=True,
                   title="CO₂ over time", labels={"recorded_at":"Time","co2":"ppm"})
    st.plotly_chart(fig3, use_container_width=True)
    fig4 = px.line(chart_df, x="recorded_at", y="aqi", markers=True,
                   title="AQI over time", labels={"recorded_at":"Time","aqi":"AQI"})
    st.plotly_chart(fig4, use_container_width=True)

st.subheader("Classification history")
counts = df["comfort_label"].value_counts().rename_axis("Classification").reset_index(name="Readings")
st.plotly_chart(px.bar(counts, x="Classification", y="Readings", color="Classification",
                       title="Number of readings by comfort class"), use_container_width=True)

st.subheader("Reading history")
show_simulated = st.checkbox("Include simulated data", value=True)
view = df if show_simulated else df[df["source"] == "MANUAL"]
st.dataframe(view[["recorded_at","temperature","humidity","co2","aqi","source","comfort_label"]],
             use_container_width=True, hide_index=True)

st.download_button("Download readings as CSV", data=view.to_csv(index=False).encode("utf-8"),
                   file_name="indoor_comfort_readings.csv", mime="text/csv")

st.divider()
st.caption("Prototype thresholds are simplified educational rules, not a medical, safety or regulatory certification. Indoor comfort also depends on air speed, radiant temperature, clothing, activity and personal preference. AQI is primarily an outdoor index.")
