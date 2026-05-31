import pandas as pd
import streamlit as st
from src.analytics.anomaly_detection import detect_weather_anomalies, summarize_anomalies
from dashboard.quality_panel import render_quality_flag_breakdown
from dashboard.charts import plot_anomaly_summary_bar
from dashboard.tables import render_anomaly_table


def render_anomaly_panel(df: pd.DataFrame) -> None:
    anomalies = detect_weather_anomalies(df)
    summary = summarize_anomalies(df)

    if anomalies.empty:
        st.info(
            "No detailed anomaly flag columns found in the current dataset. "
            "Showing available quality flag summary below."
        )
        render_quality_flag_breakdown(df)
        return

    left_col, right_col = st.columns(2)

    with left_col:
        st.markdown("**Anomaly Flag Summary**")
        fig = plot_anomaly_summary_bar(summary)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            render_quality_flag_breakdown(df)

    with right_col:
        st.markdown("**Anomalous Records (sample)**")
        render_anomaly_table(df, n=30)
