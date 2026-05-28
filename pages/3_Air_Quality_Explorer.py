import streamlit as st
from src.io.readers import load_dashboard_data
from src.analytics.rankings import get_top_polluted_cities
from dashboard.theme import inject_global_css, AQI_COLORS, AQI_ORDER
from dashboard.layout import render_page_header, render_section_header, render_divider, render_empty_state
from dashboard.sidebar import render_sidebar_info
from dashboard.filters import (
    render_date_filter, render_country_filter, render_city_filter,
    render_aqi_category_filter, apply_dashboard_filters,
)
from dashboard.cards import render_kpi_row, compute_aqi_kpis
from dashboard.charts import plot_aqi_category_distribution, plot_scatter_weather_vs_aqi, plot_horizontal_bar_ranking
from dashboard.tables import render_high_pollution_table

inject_global_css()

_X_OPTIONS = {
    "Temperature (°C)": "temperature_celsius",
    "Humidity (%)": "humidity",
    "Wind Speed (km/h)": "wind_kph",
    "Pressure (mb)": "pressure_mb",
    "UV Index": "uv_index",
}
_Y_OPTIONS = {
    "PM2.5 (µg/m³)": "air_quality_PM2.5",
    "PM10 (µg/m³)": "air_quality_PM10",
    "US EPA AQI Index": "air_quality_us-epa-index",
}

_AQI_HEALTH = {
    "Good": "Air quality is satisfactory with little or no risk.",
    "Moderate": "Acceptable; some pollutants may affect unusually sensitive people.",
    "Unhealthy for Sensitive Groups": "Sensitive groups may experience health effects.",
    "Unhealthy": "Everyone may begin to experience health effects.",
    "Very Unhealthy": "Health alert: serious effects for everyone.",
    "Hazardous": "Health warning of emergency conditions.",
}


@st.cache_data(show_spinner="Loading weather data...")
def get_data():
    return load_dashboard_data()


df_full = get_data()

render_sidebar_info(df_full)

render_page_header(
    "Air Quality Explorer",
    "Analyze pollution patterns and their relationship with weather conditions.",
)

# ── Filter strip ──────────────────────────────────────────────────────────────
fc1, fc2, fc3, fc4, fc5, fc6 = st.columns([2, 2, 2, 1, 1, 1])
with fc1:
    start_date, end_date = render_date_filter(df_full, key_prefix="p3")
with fc2:
    selected_countries = render_country_filter(df_full, key_prefix="p3")
with fc3:
    selected_cities = render_city_filter(df_full, selected_countries, key_prefix="p3")
with fc4:
    selected_aqi = render_aqi_category_filter(df_full, key_prefix="p3")
with fc5:
    x_label = st.selectbox("X-axis (Weather)", list(_X_OPTIONS.keys()), key="p3_x_axis")
    x_col = _X_OPTIONS[x_label]
with fc6:
    y_label = st.selectbox("Y-axis (Pollutant)", list(_Y_OPTIONS.keys()), key="p3_y_axis")
    y_col = _Y_OPTIONS[y_label]

# ── Apply filters ─────────────────────────────────────────────────────────────
filters = {
    "start_date": start_date,
    "end_date": end_date,
    "countries": selected_countries,
    "cities": selected_cities,
    "conditions": [],
    "aqi_categories": selected_aqi,
    "quality_flag_only": False,
}
filtered_df = apply_dashboard_filters(df_full, filters)

if filtered_df.empty:
    render_empty_state()
    st.stop()

# ── AQI KPI cards ─────────────────────────────────────────────────────────────
render_section_header("Air Quality Key Metrics")
render_kpi_row(compute_aqi_kpis(filtered_df))
render_divider()

# ── Distribution + ranking ────────────────────────────────────────────────────
render_section_header("AQI Distribution & Pollution Rankings")
dist_col, rank_col = st.columns(2)

with dist_col:
    fig_dist = plot_aqi_category_distribution(filtered_df)
    if fig_dist:
        st.plotly_chart(fig_dist, use_container_width=True)
    else:
        st.info("AQI distribution not available.")

with rank_col:
    polluted = get_top_polluted_cities(filtered_df, n=10)
    if not polluted.empty:
        polluted["city_label"] = polluted["location_name"] + ", " + polluted["country"]
        fig_rank = plot_horizontal_bar_ranking(
            polluted, "avg_aqi", "city_label",
            "Top 10 Most Polluted Cities", color="#EF4444",
        )
        if fig_rank:
            st.plotly_chart(fig_rank, use_container_width=True)

render_divider()

# ── Scatter plot ──────────────────────────────────────────────────────────────
render_section_header(f"Weather vs Air Quality: {x_label} vs {y_label}")

scatter_result = plot_scatter_weather_vs_aqi(filtered_df, x_col, y_col)
if scatter_result is not None:
    fig_scatter, sampled = scatter_result
    if sampled:
        st.caption("Showing 5,000 randomly sampled points for performance.")
    st.plotly_chart(fig_scatter, use_container_width=True)
else:
    st.info("Scatter plot not available for current filter.")

render_divider()

# ── High pollution events ─────────────────────────────────────────────────────
render_section_header("High Pollution Events")
render_high_pollution_table(filtered_df, n=50)

render_divider()

# ── AQI reference ─────────────────────────────────────────────────────────────
with st.expander("AQI Category Reference"):
    st.markdown("**US EPA AQI Index Categories**")
    for cat in AQI_ORDER:
        color = AQI_COLORS.get(cat, "#9CA3AF")
        health = _AQI_HEALTH.get(cat, "")
        st.markdown(
            f'<span style="background:{color};padding:2px 10px;border-radius:6px;color:white;font-size:13px;">{cat}</span> '
            f'— {health}',
            unsafe_allow_html=True,
        )
        st.markdown("")
