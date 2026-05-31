import pandas as pd
import streamlit as st


def render_download_buttons(
    filtered_df: pd.DataFrame,
    quality_summary_df: pd.DataFrame = None,
) -> None:
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data (CSV)",
        data=csv_data,
        file_name="weather_filtered.csv",
        mime="text/csv",
    )
