import pandas as pd
import streamlit as st
from src.analytics.anomaly_detection import detect_weather_anomalies

DEFAULT_TABLE_COLUMNS = [
    "date", "location_name", "country", "temperature_celsius",
    "condition_text", "humidity", "wind_kph", "air_quality_PM2.5",
    "air_quality_us-epa-index", "aqi_category", "has_data_quality_issue",
]

HIGH_POLLUTION_TABLE_COLUMNS = [
    "date", "location_name", "country", "air_quality_PM2.5",
    "air_quality_PM10", "air_quality_us-epa-index", "aqi_category", "condition_text",
]


def render_data_table(df: pd.DataFrame, columns: list = None, max_rows: int = 500) -> None:
    if df.empty:
        st.info("No records to display.")
        return

    cols = columns or DEFAULT_TABLE_COLUMNS
    available_cols = [c for c in cols if c in df.columns]
    if not available_cols:
        available_cols = df.columns.tolist()

    display = df[available_cols].head(max_rows)
    st.caption(f"Showing {len(display):,} of {len(df):,} records")
    st.dataframe(display, use_container_width=True, height=420)


def render_high_pollution_table(df: pd.DataFrame, n: int = 50) -> None:
    if "is_high_pollution" not in df.columns:
        st.info("No high pollution flag column available.")
        return

    high_poll = df[df["is_high_pollution"] == True]  # noqa: E712
    if high_poll.empty:
        st.info("No high pollution events found in current filter.")
        return

    available_cols = [c for c in HIGH_POLLUTION_TABLE_COLUMNS if c in high_poll.columns]
    sort_col = "air_quality_PM2.5" if "air_quality_PM2.5" in high_poll.columns else available_cols[0]
    display = high_poll[available_cols].sort_values(sort_col, ascending=False).head(n)

    st.caption(f"Showing top {len(display):,} high pollution records (total: {len(high_poll):,})")
    st.dataframe(display, use_container_width=True, height=380)


def render_anomaly_table(df: pd.DataFrame, n: int = 50) -> None:
    anomalies = detect_weather_anomalies(df)
    if anomalies.empty:
        st.info("No detailed anomaly records found (requires per-metric outlier flag columns).")
        return

    preferred_cols = [
        "date", "location_name", "country", "has_data_quality_issue",
        "temperature_celsius", "air_quality_PM2.5", "air_quality_us-epa-index",
    ]
    available_cols = [c for c in preferred_cols if c in anomalies.columns]
    display = anomalies[available_cols].head(n)
    st.caption(f"Showing {len(display):,} anomalous records (total: {len(anomalies):,})")
    st.dataframe(display, use_container_width=True, height=380)
