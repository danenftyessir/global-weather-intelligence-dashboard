import streamlit as st
from src.io.readers import load_dashboard_data
from dashboard.theme import inject_global_css
from dashboard.layout import render_page_header, render_section_header, render_divider, render_empty_state
from dashboard.filters import (
    render_date_filter, render_country_filter, render_city_filter,
    render_condition_filter, render_aqi_category_filter, apply_dashboard_filters,
)
from dashboard.tables import render_data_table, DEFAULT_TABLE_COLUMNS
from dashboard.downloads import render_download_buttons

inject_global_css()


@st.cache_data(show_spinner="Loading weather data...")
def get_data():
    return load_dashboard_data()


df_full = get_data()


render_page_header(
    "Data Explorer",
    "Inspect filtered records, data quality metrics, and downloadable outputs.",
)

# ── Filter strip ──────────────────────────────────────────────────────────────
fc1, fc2, fc3, fc4, fc5 = st.columns([2, 2, 2, 2, 2])
with fc1:
    start_date, end_date = render_date_filter(df_full, key_prefix="p4")
with fc2:
    selected_countries = render_country_filter(df_full, key_prefix="p4")
with fc3:
    selected_cities = render_city_filter(df_full, selected_countries, key_prefix="p4")
with fc4:
    selected_conditions = render_condition_filter(df_full, key_prefix="p4")
with fc5:
    selected_aqi = render_aqi_category_filter(df_full, key_prefix="p4")
quality_flag_only = False

# ── Apply filters ─────────────────────────────────────────────────────────────
filters = {
    "start_date": start_date,
    "end_date": end_date,
    "countries": selected_countries,
    "cities": selected_cities,
    "conditions": selected_conditions,
    "aqi_categories": selected_aqi,
    "quality_flag_only": quality_flag_only,
}
filtered_df = apply_dashboard_filters(df_full, filters)

if filtered_df.empty:
    render_empty_state()
    st.stop()

# ── Data table with column selector ──────────────────────────────────────────
render_section_header("Filtered Data Table")

available_cols = filtered_df.columns.tolist()
default_cols = [c for c in DEFAULT_TABLE_COLUMNS if c in available_cols]
selected_columns = st.multiselect(
    "Columns to display",
    options=available_cols,
    default=default_cols,
    key="p4_column_selector",
)

render_data_table(filtered_df, columns=selected_columns or default_cols, max_rows=1000)
render_divider()

# ── Download section ──────────────────────────────────────────────────────────
render_section_header("Download Data")
render_download_buttons(filtered_df)
