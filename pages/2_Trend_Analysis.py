import streamlit as st
from src.io.readers import load_dashboard_data
from dashboard.theme import inject_global_css
from dashboard.layout import render_page_header, render_section_header, render_divider, render_empty_state
from dashboard.sidebar import render_sidebar_info
from dashboard.filters import (
    render_date_filter, render_country_filter, render_city_filter,
    render_metric_selector, apply_dashboard_filters,
)
from dashboard.charts import (
    plot_time_series, plot_city_comparison_line,
    plot_monthly_heatmap, plot_hemisphere_comparison,
)
from dashboard.comparison import render_city_comparison_cards, render_hemisphere_summary

inject_global_css()

TREND_METRICS = [
    "temperature_celsius", "humidity", "precip_mm", "wind_kph",
    "uv_index", "air_quality_PM2.5", "air_quality_PM10", "air_quality_us-epa-index",
]


@st.cache_data(show_spinner="Loading weather data...")
def get_data():
    return load_dashboard_data()


df_full = get_data()

render_sidebar_info(df_full)

render_page_header(
    "Trend Analysis",
    "Track weather and air-quality changes over time across selected cities.",
)

# ── Filter strip ──────────────────────────────────────────────────────────────
fc1, fc2, fc3, fc4 = st.columns([2, 2, 2, 2])
with fc1:
    start_date, end_date = render_date_filter(df_full, key_prefix="p2")
with fc2:
    selected_metric = render_metric_selector(TREND_METRICS, default="temperature_celsius", key_prefix="p2")
with fc3:
    selected_countries = render_country_filter(df_full, key_prefix="p2")
with fc4:
    selected_cities = render_city_filter(
        df_full, selected_countries, key_prefix="p2", max_cities=5
    )

# ── Apply filters ─────────────────────────────────────────────────────────────
filters = {
    "start_date": start_date,
    "end_date": end_date,
    "countries": selected_countries,
    "cities": selected_cities,
    "conditions": [],
    "aqi_categories": [],
    "quality_flag_only": False,
}
filtered_df = apply_dashboard_filters(df_full, filters)

if filtered_df.empty:
    render_empty_state()
    st.stop()

unique_cities = filtered_df["location_name"].unique().tolist() if "location_name" in filtered_df.columns else []

# ── Time-series chart ─────────────────────────────────────────────────────────
render_section_header("Weather & Air Quality Trends Over Time")

if len(unique_cities) > 5:
    st.info(f"Showing first 5 cities out of {len(unique_cities)}. Select specific cities above to compare fewer.")

fig_ts = plot_time_series(filtered_df, metric=selected_metric, max_cities=5)
if fig_ts:
    st.plotly_chart(fig_ts, use_container_width=True)
else:
    st.info("Time-series chart not available for current filter.")

compare_cities = selected_cities if selected_cities else unique_cities[:5]
if compare_cities:
    render_city_comparison_cards(filtered_df, compare_cities, selected_metric)

render_divider()

# ── City comparison line chart ────────────────────────────────────────────────
render_section_header("City Comparison")

if len(compare_cities) >= 2:
    fig_comp = plot_city_comparison_line(filtered_df, selected_metric, compare_cities)
    if fig_comp:
        st.plotly_chart(fig_comp, use_container_width=True)
else:
    st.info("Select 2–5 cities in the filter to enable city comparison.")

render_divider()

# ── Monthly heatmap ───────────────────────────────────────────────────────────
render_section_header("Monthly Pattern Heatmap")
fig_heatmap = plot_monthly_heatmap(filtered_df, metric=selected_metric)
if fig_heatmap:
    if len(unique_cities) > 30:
        st.caption(f"Showing top 30 cities by record count (total cities: {len(unique_cities)}).")
    st.plotly_chart(fig_heatmap, use_container_width=True)
else:
    st.info("Heatmap not available for current filter.")

render_divider()

# ── Hemisphere comparison ─────────────────────────────────────────────────────
render_section_header("Hemisphere Comparison")
hemi_chart_col, hemi_cards_col = st.columns(2)

with hemi_chart_col:
    fig_hemi = plot_hemisphere_comparison(filtered_df, selected_metric)
    if fig_hemi:
        st.plotly_chart(fig_hemi, use_container_width=True)
    else:
        st.info("Hemisphere data not available.")

with hemi_cards_col:
    render_hemisphere_summary(filtered_df, selected_metric)
