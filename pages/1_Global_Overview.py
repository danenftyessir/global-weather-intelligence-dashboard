import streamlit as st
from src.io.readers import load_dashboard_data
from src.analytics.rankings import (
    get_top_hottest_cities,
    get_top_coldest_cities,
    get_top_polluted_cities,
    get_top_rainiest_cities,
)
from dashboard.theme import inject_global_css
from dashboard.layout import render_page_header, render_section_header, render_divider, render_empty_state
from dashboard.sidebar import render_sidebar_info
from dashboard.filters import (
    render_date_filter, render_country_filter, render_condition_filter,
    render_aqi_category_filter, render_metric_selector, apply_dashboard_filters,
)
from dashboard.cards import render_kpi_row, compute_global_kpis
from dashboard.maps import plot_global_weather_map
from dashboard.charts import plot_horizontal_bar_ranking
from dashboard.insight_cards import render_global_insight_highlights

inject_global_css()

TREND_METRICS = [
    "temperature_celsius", "humidity", "precip_mm", "wind_kph",
    "uv_index", "air_quality_PM2.5", "air_quality_us-epa-index",
]


@st.cache_data(show_spinner="Loading weather data...")
def get_data():
    return load_dashboard_data()


df_full = get_data()

render_sidebar_info(df_full)

render_page_header(
    "Global Overview",
    "Explore weather and air-quality patterns across capital cities worldwide.",
)

# ── Filter strip ──────────────────────────────────────────────────────────────
fc1, fc2, fc3, fc4, fc5 = st.columns([2, 2, 2, 2, 2])
with fc1:
    start_date, end_date = render_date_filter(df_full, key_prefix="p1")
with fc2:
    selected_countries = render_country_filter(df_full, key_prefix="p1")
with fc3:
    selected_conditions = render_condition_filter(df_full, key_prefix="p1")
with fc4:
    selected_aqi = render_aqi_category_filter(df_full, key_prefix="p1")
with fc5:
    selected_metric = render_metric_selector(TREND_METRICS, default="temperature_celsius", key_prefix="p1")

# ── Apply filters ─────────────────────────────────────────────────────────────
filters = {
    "start_date": start_date,
    "end_date": end_date,
    "countries": selected_countries,
    "cities": [],
    "conditions": selected_conditions,
    "aqi_categories": selected_aqi,
    "quality_flag_only": False,
}
filtered_df = apply_dashboard_filters(df_full, filters)

if filtered_df.empty:
    render_empty_state()
    st.stop()

# ── KPI cards ─────────────────────────────────────────────────────────────────
render_section_header("Key Metrics")
render_kpi_row(compute_global_kpis(filtered_df))
render_divider()

# ── Map + rankings ────────────────────────────────────────────────────────────
render_section_header("Global Weather Map & Top Rankings")
map_col, right_col = st.columns([13, 7])

with map_col:
    fig_map = plot_global_weather_map(filtered_df, metric=selected_metric)
    if fig_map:
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("Map could not be rendered for current filter.")

with right_col:
    hottest = get_top_hottest_cities(filtered_df, n=10)
    if not hottest.empty:
        hottest["city_label"] = hottest["location_name"] + ", " + hottest["country"]
        fig_hot = plot_horizontal_bar_ranking(
            hottest, "avg_temperature_celsius", "city_label",
            "Top 10 Hottest Cities", color="#F59E0B",
        )
        if fig_hot:
            st.plotly_chart(fig_hot, use_container_width=True)

    polluted = get_top_polluted_cities(filtered_df, n=10)
    if not polluted.empty:
        polluted["city_label"] = polluted["location_name"] + ", " + polluted["country"]
        fig_poll = plot_horizontal_bar_ranking(
            polluted, "avg_aqi", "city_label",
            "Top 10 Most Polluted Cities", color="#EF4444",
        )
        if fig_poll:
            st.plotly_chart(fig_poll, use_container_width=True)

render_divider()

# ── Secondary rankings ────────────────────────────────────────────────────────
render_section_header("Additional Rankings")
cold_col, rain_col = st.columns(2)

with cold_col:
    coldest = get_top_coldest_cities(filtered_df, n=10)
    if not coldest.empty:
        coldest["city_label"] = coldest["location_name"] + ", " + coldest["country"]
        fig_cold = plot_horizontal_bar_ranking(
            coldest, "avg_temperature_celsius", "city_label",
            "Top 10 Coldest Cities", color="#06B6D4",
        )
        if fig_cold:
            st.plotly_chart(fig_cold, use_container_width=True)

with rain_col:
    rainiest = get_top_rainiest_cities(filtered_df, n=10)
    if not rainiest.empty:
        rainiest["city_label"] = rainiest["location_name"] + ", " + rainiest["country"]
        fig_rain = plot_horizontal_bar_ranking(
            rainiest, "avg_precip_mm", "city_label",
            "Top 10 Rainiest Cities", color="#3B82F6",
        )
        if fig_rain:
            st.plotly_chart(fig_rain, use_container_width=True)

render_divider()

# ── Insight highlight cards ───────────────────────────────────────────────────
render_section_header("Global Insight Highlights")
render_global_insight_highlights(filtered_df)
