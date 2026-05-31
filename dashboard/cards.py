import pandas as pd
import streamlit as st
from src.utils.formatting import (
    fmt_temperature, fmt_percent, fmt_integer, fmt_pm25, fmt_aqi_index, fmt_float,
)
from dashboard.theme import (
    TEXT_PRIMARY, COLOR_TEMPERATURE, COLOR_HUMIDITY, COLOR_COMFORT,
    COLOR_DANGER, COLOR_WARNING, COLOR_INFO, COLOR_SUCCESS,
)
from dashboard.icons import (
    ICON_THERMOMETER, ICON_DROPLET, ICON_FACTORY, ICON_CLOUD,
    ICON_CLOUD_RAIN, ICON_ALERT_TRIANGLE, ICON_DATABASE, ICON_FLAME,
    ICON_BAR_CHART,
)


def render_kpi_card(
    label: str,
    value: str,
    color: str = None,
    icon: str = "",
    help_text: str = "",
) -> None:
    color = color or TEXT_PRIMARY
    icon_html = f"{icon} " if icon else ""
    help_html = f'<div class="kpi-help">{help_text}</div>' if help_text else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{icon_html}{label}</div>
            <div class="kpi-value" style="color:{color};">{value}</div>
            {help_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(metrics: list) -> None:
    if not metrics:
        return
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            render_kpi_card(
                label=m.get("label", ""),
                value=m.get("value", "—"),
                color=m.get("color"),
                icon=m.get("icon", ""),
                help_text=m.get("help_text", ""),
            )
    st.markdown("<br>", unsafe_allow_html=True)


def compute_global_kpis(df: pd.DataFrame) -> list:
    avg_temp = fmt_temperature(df["temperature_celsius"].mean() if "temperature_celsius" in df.columns else None)
    avg_hum = fmt_percent(df["humidity"].mean() if "humidity" in df.columns else None)
    avg_pm25_val = df["air_quality_PM2.5"].mean() if "air_quality_PM2.5" in df.columns else None
    avg_pm25 = fmt_pm25(avg_pm25_val)
    avg_aqi_val = df["air_quality_us-epa-index"].mean() if "air_quality_us-epa-index" in df.columns else None
    avg_aqi = fmt_aqi_index(avg_aqi_val)
    rainy_count = fmt_integer(int(df["is_rainy_day"].sum()) if "is_rainy_day" in df.columns else 0)
    quality_count = fmt_integer(int(df["has_data_quality_issue"].sum()) if "has_data_quality_issue" in df.columns else 0)

    return [
        {"label": "Avg Temperature", "value": avg_temp, "color": COLOR_TEMPERATURE, "icon": ICON_THERMOMETER},
        {"label": "Avg Humidity", "value": avg_hum, "color": COLOR_HUMIDITY, "icon": ICON_DROPLET},
        {"label": "Avg PM2.5", "value": avg_pm25, "color": COLOR_DANGER, "icon": ICON_FACTORY},
        {"label": "Avg AQI Index", "value": avg_aqi, "color": COLOR_WARNING, "icon": ICON_BAR_CHART},
        {"label": "Rainy Day Records", "value": rainy_count, "color": COLOR_INFO, "icon": ICON_CLOUD_RAIN},
        {"label": "Quality Issue Records", "value": quality_count, "color": COLOR_DANGER, "icon": ICON_ALERT_TRIANGLE},
    ]


def compute_aqi_kpis(df: pd.DataFrame) -> list:
    avg_pm25 = fmt_pm25(df["air_quality_PM2.5"].mean() if "air_quality_PM2.5" in df.columns else None)
    avg_pm10_val = df["air_quality_PM10"].mean() if "air_quality_PM10" in df.columns else None
    avg_pm10 = fmt_float(avg_pm10_val) + " µg/m³" if avg_pm10_val is not None else "—"
    avg_aqi = fmt_aqi_index(df["air_quality_us-epa-index"].mean() if "air_quality_us-epa-index" in df.columns else None)
    high_poll = fmt_integer(int(df["is_high_pollution"].sum()) if "is_high_pollution" in df.columns else 0)

    return [
        {"label": "Avg PM2.5", "value": avg_pm25, "color": COLOR_DANGER, "icon": ICON_FACTORY},
        {"label": "Avg PM10", "value": avg_pm10, "color": COLOR_WARNING, "icon": ICON_CLOUD},
        {"label": "Avg AQI Index", "value": avg_aqi, "color": COLOR_WARNING, "icon": ICON_BAR_CHART},
        {"label": "High Pollution Records", "value": high_poll, "color": COLOR_DANGER, "icon": ICON_ALERT_TRIANGLE},
    ]


def compute_quality_kpis(df: pd.DataFrame) -> list:
    total = fmt_integer(len(df))
    quality_issues = fmt_integer(int(df["has_data_quality_issue"].sum()) if "has_data_quality_issue" in df.columns else 0)
    rainy = fmt_integer(int(df["is_rainy_day"].sum()) if "is_rainy_day" in df.columns else 0)
    extreme_heat = fmt_integer(int(df["is_extreme_heat"].sum()) if "is_extreme_heat" in df.columns else 0)
    high_poll = fmt_integer(int(df["is_high_pollution"].sum()) if "is_high_pollution" in df.columns else 0)

    return [
        {"label": "Total Records", "value": total, "icon": ICON_DATABASE},
        {"label": "Quality Issue Records", "value": quality_issues, "color": COLOR_DANGER, "icon": ICON_ALERT_TRIANGLE},
        {"label": "Rainy Day Records", "value": rainy, "color": COLOR_INFO, "icon": ICON_CLOUD_RAIN},
        {"label": "Extreme Heat Records", "value": extreme_heat, "color": COLOR_WARNING, "icon": ICON_FLAME},
        {"label": "High Pollution Records", "value": high_poll, "color": COLOR_DANGER, "icon": ICON_FACTORY},
    ]
