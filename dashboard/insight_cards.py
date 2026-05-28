import pandas as pd
import streamlit as st
from src.analytics.storytelling import generate_global_insight_highlights, generate_city_insight_summary
from src.utils.formatting import fmt_temperature, fmt_aqi_index, fmt_float
from dashboard.theme import COLOR_DANGER, COLOR_INFO, COLOR_SUCCESS, COLOR_WARNING, TEXT_MUTED
from dashboard.icons import ICON_FLAME, ICON_SNOWFLAKE, ICON_FACTORY, ICON_SMILE, ICON_CLOUD_RAIN, ICON_MAP_PIN


def render_global_insight_highlights(df: pd.DataFrame) -> None:
    try:
        insights = generate_global_insight_highlights(df)
    except Exception as e:
        st.warning(f"Could not generate insights: {e}")
        return

    if not insights:
        st.info("Not enough data to generate insight highlights.")
        return

    cards = []

    hottest = insights.get("hottest_record")
    if hottest:
        cards.append({
            "icon": ICON_FLAME,
            "category": "Hottest Record",
            "city": f"{hottest['city']}, {hottest['country']}",
            "value": fmt_temperature(hottest["temperature_celsius"]),
            "color": COLOR_DANGER,
        })

    coldest = insights.get("coldest_record")
    if coldest:
        cards.append({
            "icon": ICON_SNOWFLAKE,
            "category": "Coldest Record",
            "city": f"{coldest['city']}, {coldest['country']}",
            "value": fmt_temperature(coldest["temperature_celsius"]),
            "color": COLOR_INFO,
        })

    polluted = insights.get("most_polluted_city")
    if polluted:
        cards.append({
            "icon": ICON_FACTORY,
            "category": "Most Polluted City",
            "city": f"{polluted['city']}, {polluted['country']}",
            "value": f"AQI {polluted['avg_aqi']:.2f}",
            "color": COLOR_DANGER,
        })

    comfortable = insights.get("most_comfortable_city")
    if comfortable:
        cards.append({
            "icon": ICON_SMILE,
            "category": "Most Comfortable City",
            "city": f"{comfortable['city']}, {comfortable['country']}",
            "value": f"Score {comfortable['avg_comfort_score']:.3f}",
            "color": COLOR_SUCCESS,
        })

    if not cards:
        st.info("Insight data not available.")
        return

    cols = st.columns(len(cards))
    for col, card in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-category">{card['icon']} {card['category']}</div>
                    <div class="insight-city">{card['city']}</div>
                    <div class="insight-value" style="color:{card['color']};">{card['value']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    rainy = insights.get("total_rainy_day_records")
    extreme_heat = insights.get("total_extreme_heat_records")
    if rainy is not None or extreme_heat is not None:
        st.markdown("<br>", unsafe_allow_html=True)
        extra_cols = st.columns(2)
        if rainy is not None:
            with extra_cols[0]:
                st.metric("Rainy Day Records", f"{rainy:,}")
        if extreme_heat is not None:
            with extra_cols[1]:
                st.metric("Extreme Heat Records", f"{extreme_heat:,}")


def render_city_insight_card(df: pd.DataFrame, city_name: str) -> None:
    summary = generate_city_insight_summary(df, city_name)
    if not summary or "error" in summary:
        st.info(f"No data available for {city_name}.")
        return

    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-city">{ICON_MAP_PIN}{city_name}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Avg Temp", fmt_temperature(summary.get("avg_temperature_celsius")))
        st.metric("Avg Humidity", f"{summary.get('avg_humidity', '—'):.1f}%" if summary.get("avg_humidity") else "—")
    with col2:
        st.metric("Avg Precip", f"{summary.get('avg_precip_mm', '—'):.1f} mm" if summary.get("avg_precip_mm") else "—")
        st.metric("Avg UV Index", fmt_float(summary.get("avg_uv_index")))
    with col3:
        st.metric("Comfort Score", fmt_float(summary.get("avg_comfort_score"), decimals=3))
        st.metric("Avg AQI", fmt_aqi_index(summary.get("avg_aqi")))
