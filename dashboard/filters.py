import datetime
import pandas as pd
import streamlit as st
from src.utils.dataframe_utils import safe_filter_date, safe_filter_multiselect, get_sorted_unique
from dashboard.theme import METRIC_LABELS, METRIC_DESCRIPTIONS


def render_date_filter(df: pd.DataFrame, key_prefix: str = "") -> tuple:
    if "date" not in df.columns:
        today = datetime.date.today()
        return today, today

    valid_dates = df["date"].dropna()
    min_date = valid_dates.min() if not valid_dates.empty else datetime.date(2024, 1, 1)
    max_date = valid_dates.max() if not valid_dates.empty else datetime.date.today()

    result = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key=f"{key_prefix}_date_range",
    )
    st.caption("Filter data by measurement date range.")

    if isinstance(result, (list, tuple)) and len(result) == 2:
        return result[0], result[1]
    if isinstance(result, datetime.date):
        return result, result
    return min_date, max_date


def render_country_filter(df: pd.DataFrame, key_prefix: str = "") -> list:
    options = get_sorted_unique(df, "country")
    selected = st.multiselect(
        "Country",
        options=options,
        default=[],
        key=f"{key_prefix}_countries",
        placeholder="All countries",
    )
    st.caption("Select one or more countries. Leave empty for all countries.")
    return selected


def render_city_filter(
    df: pd.DataFrame,
    selected_countries: list,
    key_prefix: str = "",
    max_cities: int = None,
) -> list:
    source = df
    if selected_countries:
        source = df[df["country"].isin(selected_countries)]
    options = get_sorted_unique(source, "location_name")

    selected = st.multiselect(
        "City",
        options=options,
        default=[],
        key=f"{key_prefix}_cities",
        placeholder="All cities",
        max_selections=max_cities,
    )
    if not selected_countries:
        st.caption("Select a country first to filter the city list.")
    else:
        limit_note = f" Max {max_cities} cities." if max_cities else ""
        st.caption(f"Select specific cities from the chosen countries.{limit_note} Leave empty for all cities.")
    return selected


def render_condition_filter(df: pd.DataFrame, key_prefix: str = "") -> list:
    options = get_sorted_unique(df, "weather_group")
    selected = st.multiselect(
        "Weather Condition",
        options=options,
        default=[],
        key=f"{key_prefix}_conditions",
        placeholder="All conditions",
    )
    st.caption("Weather condition groups: Clear, Cloudy, Rainy, Snowy, etc.")
    return selected


def render_aqi_category_filter(df: pd.DataFrame, key_prefix: str = "") -> list:
    from dashboard.theme import AQI_ORDER
    options = get_sorted_unique(df, "aqi_category")
    ordered = [c for c in AQI_ORDER if c in options]
    selected = st.multiselect(
        "AQI Category",
        options=ordered,
        default=[],
        key=f"{key_prefix}_aqi_cats",
        placeholder="All categories",
    )
    st.caption("US EPA air quality categories: Good → Hazardous.")
    return selected


def render_metric_selector(
    available_metrics: list,
    default: str,
    key_prefix: str = "",
) -> str:
    labels = [METRIC_LABELS.get(m, m) for m in available_metrics]
    default_idx = available_metrics.index(default) if default in available_metrics else 0
    selected_label = st.selectbox(
        "Metric",
        options=labels,
        index=default_idx,
        key=f"{key_prefix}_metric",
        help="Select a weather or air quality metric to visualize.",
    )
    idx = labels.index(selected_label)
    metric = available_metrics[idx]
    desc = METRIC_DESCRIPTIONS.get(metric, "")
    st.caption(f"ℹ️ {desc}" if desc else "Metric shown in the visualizations.")
    return metric


def render_pollutant_selector(key_prefix: str = "") -> str:
    options = {
        "PM2.5 (µg/m³)": "air_quality_PM2.5",
        "PM10 (µg/m³)": "air_quality_PM10",
        "US EPA AQI Index": "air_quality_us-epa-index",
    }
    label = st.selectbox(
        "Pollutant",
        options=list(options.keys()),
        key=f"{key_prefix}_pollutant",
    )
    st.caption("Pollutant shown on the Y-axis of the scatter plot.")
    return options[label]


def render_quality_flag_filter(key_prefix: str = "") -> bool:
    result = st.checkbox(
        "Show only records with quality issues",
        value=False,
        key=f"{key_prefix}_quality_flag",
    )
    st.caption("Show only records with anomalies or data quality flags.")
    return result


def apply_dashboard_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    result = df.copy()

    start = filters.get("start_date")
    end = filters.get("end_date")
    if start is not None and end is not None:
        result = safe_filter_date(result, start, end)

    result = safe_filter_multiselect(result, "country", filters.get("countries", []))
    result = safe_filter_multiselect(result, "location_name", filters.get("cities", []))
    result = safe_filter_multiselect(result, "weather_group", filters.get("conditions", []))
    result = safe_filter_multiselect(result, "aqi_category", filters.get("aqi_categories", []))

    if filters.get("quality_flag_only", False):
        if "has_data_quality_issue" in result.columns:
            result = result[result["has_data_quality_issue"] == True]  # noqa: E712

    return result
