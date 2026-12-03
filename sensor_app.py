
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Page setup
st.set_page_config(
    page_title="Sensor Temperature Dashboard",
    page_icon="🌡️",
    layout="wide"
)

DATA_PATH = Path(__file__).parent / "data" / "sensor_data.csv"


# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["Temperature"] = pd.to_numeric(
        df["Temperature"], errors="coerce"
    )

    df = df.dropna(
        subset=["Timestamp", "Sensor_ID", "Temperature"]
    )

    df["Sensor_ID"] = df["Sensor_ID"].astype(str)
    return df.sort_values("Timestamp")


df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

sensors = sorted(df["Sensor_ID"].unique())

selected_sensors = st.sidebar.multiselect(
    "Select sensors",
    sensors,
    default=sensors
)

filtered = df[df["Sensor_ID"].isin(selected_sensors)]

if filtered.empty:
    st.warning("Please select at least one sensor.")
    st.stop()

# Dashboard title
st.title("🌡️ Sensor Temperature Monitoring Dashboard")

st.caption(
    f"Monitoring {len(selected_sensors)} sensors "
    f"across {len(filtered):,} temperature readings."
)

# KPI metrics
avg_temp = filtered["Temperature"].mean()
min_temp = filtered["Temperature"].min()
max_temp = filtered["Temperature"].max()
total_readings = len(filtered)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Average Temperature", f"{avg_temp:.2f} °C")
c2.metric("Minimum Temperature", f"{min_temp:.2f} °C")
c3.metric("Maximum Temperature", f"{max_temp:.2f} °C")
c4.metric("Total Readings", f"{total_readings:,}")

st.divider()

# Charts
tab1, tab2, tab3, tab4 = st.tabs(
    ["Temperature Trends", "Sensor Comparison",
     "Distribution", "Raw Data"]
)

with tab1:
    st.subheader("Temperature Changes Over Time")

    fig = px.line(
        filtered,
        x="Timestamp",
        y="Temperature",
        color="Sensor_ID",
        markers=True,
        title="Temperature Trends by Sensor",
        labels={
            "Timestamp": "Time",
            "Temperature": "Temperature (°C)",
            "Sensor_ID": "Sensor"
        }
    )

    st.plotly_chart(fig, width="stretch")

with tab2:
    st.subheader("Average Temperature by Sensor")

    sensor_avg = (
        filtered.groupby("Sensor_ID", as_index=False)
        ["Temperature"].mean()
    )

    fig = px.bar(
        sensor_avg,
        x="Sensor_ID",
        y="Temperature",
        color="Temperature",
        text_auto=".2f",
        title="Average Temperature Comparison",
        labels={"Temperature": "Average Temperature (°C)"}
    )

    st.plotly_chart(fig, width="stretch")

with tab3:
    st.subheader("Temperature Distribution")

    fig = px.histogram(
        filtered,
        x="Temperature",
        color="Sensor_ID",
        nbins=20,
        barmode="overlay",
        title="Distribution of Temperature Readings",
        labels={"Temperature": "Temperature (°C)"}
    )

    st.plotly_chart(fig, width="stretch")

with tab4:
    st.subheader("Sensor Readings")

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download Sensor Data",
        filtered.to_csv(index=False),
        file_name="filtered_sensor_data.csv",
        mime="text/csv"
    )

# Data analysis
st.divider()
st.subheader("📊 Data Analysis")

highest_sensor = sensor_avg.loc[
    sensor_avg["Temperature"].idxmax()
]

lowest_sensor = sensor_avg.loc[
    sensor_avg["Temperature"].idxmin()
]

st.markdown(
    f"""
    This dashboard analyses temperature readings collected from
    **{len(selected_sensors)} sensors**, containing **{total_readings:,}**
    records. The overall average temperature is **{avg_temp:.2f} °C**,
    with a minimum of **{min_temp:.2f} °C** and a maximum of
    **{max_temp:.2f} °C**.

    **{highest_sensor['Sensor_ID']}** recorded the highest average
    temperature at **{highest_sensor['Temperature']:.2f} °C**,
    while **{lowest_sensor['Sensor_ID']}** recorded the lowest average
    at **{lowest_sensor['Temperature']:.2f} °C**.

    The charts help identify temperature trends, compare sensor
    performance and understand the distribution of readings.
    """
)

st.caption("Data source: sensor_data.csv")
