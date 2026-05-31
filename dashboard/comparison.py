import pandas as pd
import streamlit as st
from src.utils.formatting import fmt_temperature, fmt_float, fmt_percent
from dashboard.theme import get_metric_label, get_metric_color, TEXT_SECONDARY
from dashboard.icons import ICON_MAP_PIN, ICON_GLOBE


def render_city_comparison_cards(
    df: pd.DataFrame,
    cities: list,
    metric: str,
) -> None:
    if not cities or df.empty or metric not in df.columns:
        st.info("Select cities and a metric to compare.")
        return

    cities = cities[:5]
    cols = st.columns(len(cities))
    metric_label = get_metric_label(metric)
    color = get_metric_color(metric)

    for col, city in zip(cols, cities):
        city_df = df[df["location_name"] == city]
        if city_df.empty:
            with col:
                st.metric(city, "—")
            continue

        avg_val = city_df[metric].mean()
        min_val = city_df[metric].min()
        max_val = city_df[metric].max()

        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{ICON_MAP_PIN}{city}</div>
                    <div class="kpi-value" style="color:{color};">{avg_val:.2f}</div>
                    <div class="kpi-help">{metric_label} | avg</div>
                    <div style="font-size:11px;color:{TEXT_SECONDARY};margin-top:4px;">
                        Min: {min_val:.2f} · Max: {max_val:.2f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)


def render_hemisphere_summary(df: pd.DataFrame, metric: str) -> None:
    if df.empty or "hemisphere" not in df.columns or metric not in df.columns:
        st.info("Hemisphere data not available.")
        return

    metric_label = get_metric_label(metric)
    color = get_metric_color(metric)

    hemi_agg = df.groupby("hemisphere")[metric].mean()
    cols = st.columns(len(hemi_agg))
    for col, (hemi, val) in zip(cols, hemi_agg.items()):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{ICON_GLOBE}{hemi} Hemisphere</div>
                    <div class="kpi-value" style="color:{color};">{val:.2f}</div>
                    <div class="kpi-help">Avg {metric_label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("<br>", unsafe_allow_html=True)
