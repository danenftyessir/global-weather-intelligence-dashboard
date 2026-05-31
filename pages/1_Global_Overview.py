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
from dashboard.filters import (
    render_date_filter, render_condition_filter,
    render_aqi_category_filter, render_metric_selector, apply_dashboard_filters,
)
from dashboard.cards import render_kpi_row, compute_global_kpis
from dashboard.maps import plot_choropleth_animated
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


@st.cache_data(show_spinner=False)
def _build_daily_animation(fdf, metric):
    return plot_choropleth_animated(fdf, metric, freq="day")


df_full = get_data()


render_page_header(
    "Global Overview",
    "Explore weather and air-quality patterns across capital cities worldwide.",
)

# ── Filter strip ──────────────────────────────────────────────────────────────
fc1, fc2, fc3, fc4 = st.columns([2, 2, 2, 2])
with fc1:
    start_date, end_date = render_date_filter(df_full, key_prefix="p1")
with fc2:
    selected_metric = render_metric_selector(TREND_METRICS, default="temperature_celsius", key_prefix="p1")
with fc3:
    selected_conditions = render_condition_filter(df_full, key_prefix="p1")
with fc4:
    selected_aqi = render_aqi_category_filter(df_full, key_prefix="p1")
selected_countries = []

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

# ── Map (full width, animated choropleth) ────────────────────────────────────
render_section_header("Global Weather Map")

@st.fragment
def _render_animated_map(fdf, metric):
    import pandas as _pd

    dates_raw = sorted([_pd.Timestamp(d).date() for d in fdf["date"].dropna().unique()])
    if not dates_raw:
        st.info("No date data available for the current filter.")
        return

    _SS_JUMP = "p1_anim_jump"
    if _SS_JUMP not in st.session_state or st.session_state[_SS_JUMP] not in dates_raw:
        st.session_state[_SS_JUMP] = dates_raw[0]

    with st.spinner("Building daily animation…"):
        fig_anim = _build_daily_animation(fdf, metric)

    if not fig_anim:
        st.info("Map could not be rendered for the current filter.")
        return

    # Set starting frame based on jump date
    jump_date = st.session_state[_SS_JUMP]
    dates_str = [str(d) for d in dates_raw]
    closest_str = str(min(dates_raw, key=lambda d: abs((d - jump_date).days)))
    if fig_anim.layout.sliders and closest_str in dates_str:
        fig_anim.layout.sliders[0].active = dates_str.index(closest_str)

    st.plotly_chart(fig_anim, use_container_width=True)

    # Jump to date below the Plotly animation slider — narrow column so it doesn't stretch
    jmp_col, _ = st.columns([1, 3])
    with jmp_col:
        st.date_input(
            "Jump to date",
            value=st.session_state[_SS_JUMP],
            min_value=dates_raw[0],
            max_value=dates_raw[-1],
            key=_SS_JUMP,
        )

_render_animated_map(filtered_df, selected_metric)

render_divider()

# ── Rankings ──────────────────────────────────────────────────────────────────
render_section_header("Top Rankings")
hot_col, poll_col, cold_col, rain_col = st.columns(4)

_no_modebar = {"displayModeBar": False}

with hot_col:
    hottest = get_top_hottest_cities(filtered_df, n=10)
    if not hottest.empty:
        hottest["city_label"] = hottest["location_name"] + ", " + hottest["country"]
        fig_hot = plot_horizontal_bar_ranking(
            hottest, "avg_temperature_celsius", "city_label",
            f"Top {len(hottest)} Hottest Cities", color="#F59E0B",
        )
        if fig_hot:
            st.plotly_chart(fig_hot, use_container_width=True, config=_no_modebar)

with poll_col:
    polluted = get_top_polluted_cities(filtered_df, n=10)
    if not polluted.empty:
        polluted["city_label"] = polluted["location_name"] + ", " + polluted["country"]
        fig_poll = plot_horizontal_bar_ranking(
            polluted, "avg_aqi", "city_label",
            "Most Polluted Cities", color="#EF4444",
        )
        if fig_poll:
            st.plotly_chart(fig_poll, use_container_width=True, config=_no_modebar)

with cold_col:
    coldest = get_top_coldest_cities(filtered_df, n=10)
    if not coldest.empty:
        coldest["city_label"] = coldest["location_name"] + ", " + coldest["country"]
        fig_cold = plot_horizontal_bar_ranking(
            coldest, "avg_temperature_celsius", "city_label",
            f"Top {len(coldest)} Coldest Cities", color="#06B6D4",
        )
        if fig_cold:
            st.plotly_chart(fig_cold, use_container_width=True, config=_no_modebar)

with rain_col:
    rainiest = get_top_rainiest_cities(filtered_df, n=10)
    if not rainiest.empty:
        rainiest["city_label"] = rainiest["location_name"] + ", " + rainiest["country"]
        fig_rain = plot_horizontal_bar_ranking(
            rainiest, "avg_precip_mm", "city_label",
            f"Top {len(rainiest)} Rainiest Cities", color="#3B82F6",
        )
        if fig_rain:
            st.plotly_chart(fig_rain, use_container_width=True, config=_no_modebar)

render_divider()

# ── Insight highlight cards ───────────────────────────────────────────────────
render_section_header("Insight Highlights")
render_global_insight_highlights(filtered_df)
