import pandas as pd
import streamlit as st


def render_sidebar_info(df: pd.DataFrame) -> None:
    with st.sidebar:
        st.markdown("### Global Weather Dashboard")
        st.markdown("IF4061 Data and Information Visualization")
        st.divider()

        if df.empty:
            st.caption("No data loaded.")
            return

        total_rows = len(df)
        n_countries = df["country"].nunique() if "country" in df.columns else "—"
        n_cities = df["location_name"].nunique() if "location_name" in df.columns else "—"

        date_min = date_max = "—"
        if "date" in df.columns:
            valid_dates = df["date"].dropna()
            if not valid_dates.empty:
                date_min = str(valid_dates.min())
                date_max = str(valid_dates.max())

        st.markdown("**Dataset Summary**")
        st.caption(f"Rows: {total_rows:,}")
        st.caption(f"Countries: {n_countries}")
        st.caption(f"Cities: {n_cities}")
        st.caption(f"Date range: {date_min} → {date_max}")
        st.divider()
        st.caption("Source: World Weather Repository")
