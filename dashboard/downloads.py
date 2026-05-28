import pandas as pd
import streamlit as st
from src.analytics.anomaly_detection import summarize_anomalies


def render_download_buttons(
    filtered_df: pd.DataFrame,
    quality_summary_df: pd.DataFrame = None,
) -> None:
    col1, col2 = st.columns(2)

    with col1:
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered Data (CSV)",
            data=csv_data,
            file_name="weather_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:
        if quality_summary_df is not None and not quality_summary_df.empty:
            qr_data = quality_summary_df.to_csv(index=False).encode("utf-8")
        else:
            qr_df = summarize_anomalies(filtered_df)
            qr_data = qr_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download Quality Report (CSV)",
            data=qr_data,
            file_name="weather_quality_report.csv",
            mime="text/csv",
            use_container_width=True,
        )
