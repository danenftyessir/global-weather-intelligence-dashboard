import pandas as pd
from src.config.paths import (
    WEATHER_CLEANED_PATH, WEATHER_DASHBOARD_READY_PATH,
    WEATHER_CITY_SUMMARY_PATH, WEATHER_MONTHLY_SUMMARY_PATH,
    WEATHER_AQI_SUMMARY_PATH, DATA_QUALITY_REPORT_PATH,
)
from src.config.schema import DASHBOARD_KEEP_COLUMNS
from src.io.writers import save_csv

_DERIVED_COLS = [
    "date", "year", "month", "month_name", "week", "day",
    "temperature_category", "humidity_category",
    "uv_risk_category", "aqi_category", "pm25_category",
    "weather_group", "is_rainy_day", "is_extreme_heat",
    "is_high_pollution", "comfort_score", "comfort_category",
    "hemisphere", "has_data_quality_issue",
]

_CITY_PAIRS = [
    ("temperature_celsius", "avg_temperature_celsius", "mean"),
    ("temperature_celsius", "max_temperature_celsius", "max"),
    ("temperature_celsius", "min_temperature_celsius", "min"),
    ("humidity",            "avg_humidity",            "mean"),
    ("precip_mm",           "avg_precip_mm",           "mean"),
    ("uv_index",            "avg_uv_index",            "mean"),
    ("air_quality_PM2.5",   "avg_pm25",                "mean"),
    ("air_quality_PM10",    "avg_pm10",                "mean"),
    ("air_quality_us-epa-index", "avg_aqi",            "mean"),
    ("comfort_score",       "avg_comfort_score",       "mean"),
]

_MONTHLY_PAIRS = [
    ("temperature_celsius",      "avg_temperature_celsius", "mean"),
    ("humidity",                 "avg_humidity",            "mean"),
    ("precip_mm",                "total_precip_mm",         "sum"),
    ("uv_index",                 "avg_uv_index",            "mean"),
    ("air_quality_PM2.5",        "avg_pm25",                "mean"),
    ("air_quality_PM10",         "avg_pm10",                "mean"),
    ("air_quality_us-epa-index", "avg_aqi",                 "mean"),
    ("comfort_score",            "avg_comfort_score",       "mean"),
]

_AQI_PAIRS = [
    ("air_quality_PM2.5",          "avg_pm25",   "mean"),
    ("air_quality_PM10",           "avg_pm10",   "mean"),
    ("air_quality_us-epa-index",   "avg_aqi",    "mean"),
    ("air_quality_Carbon_Monoxide","avg_co",      "mean"),
    ("air_quality_Ozone",          "avg_ozone",  "mean"),
    ("air_quality_Nitrogen_dioxide","avg_no2",   "mean"),
    ("air_quality_Sulphur_dioxide", "avg_so2",   "mean"),
]


def create_dashboard_ready_dataset(df):
    base = [c for c in DASHBOARD_KEEP_COLUMNS if c in df.columns]
    extra = [c for c in _DERIVED_COLS if c in df.columns and c not in base]
    return df[base + extra].copy()


def create_city_summary(df):
    group_cols = [c for c in ["country", "location_name"] if c in df.columns]
    if not group_cols:
        return pd.DataFrame()

    named_agg = {
        new_name: (col, func)
        for col, new_name, func in _CITY_PAIRS
        if col in df.columns
    }
    summary = df.groupby(group_cols).agg(**named_agg).reset_index()

    # Coordinates: first observed value per city
    for coord in ["latitude", "longitude"]:
        if coord in df.columns:
            coords = df.groupby(group_cols)[coord].first().reset_index()
            summary = summary.merge(coords, on=group_cols, how="left")

    # Boolean indicator counts
    for flag, count_col in [
        ("is_rainy_day",       "rainy_day_count"),
        ("is_extreme_heat",    "extreme_heat_day_count"),
        ("is_high_pollution",  "high_pollution_day_count"),
    ]:
        if flag in df.columns:
            counts = df.groupby(group_cols)[flag].sum().reset_index().rename(columns={flag: count_col})
            summary = summary.merge(counts, on=group_cols, how="left")

    record_counts = df.groupby(group_cols).size().reset_index(name="record_count")
    summary = summary.merge(record_counts, on=group_cols, how="left")
    return summary


def create_monthly_summary(df):
    group_cols = [c for c in ["year", "month", "month_name", "country", "location_name"] if c in df.columns]
    if not group_cols:
        return pd.DataFrame()
    named_agg = {
        new_name: (col, func)
        for col, new_name, func in _MONTHLY_PAIRS
        if col in df.columns
    }
    return df.groupby(group_cols).agg(**named_agg).reset_index()


def create_air_quality_summary(df):
    group_cols = [c for c in ["country", "location_name"] if c in df.columns]
    if not group_cols:
        return pd.DataFrame()
    named_agg = {
        new_name: (col, func)
        for col, new_name, func in _AQI_PAIRS
        if col in df.columns
    }
    if not named_agg:
        return pd.DataFrame()
    summary = df.groupby(group_cols).agg(**named_agg).reset_index()
    if "aqi_category" in df.columns:
        mode_aqi = (
            df.groupby(group_cols)["aqi_category"]
            .agg(lambda x: x.mode().iat[0] if len(x) > 0 else "Unknown")
            .reset_index()
            .rename(columns={"aqi_category": "dominant_aqi_category"})
        )
        summary = summary.merge(mode_aqi, on=group_cols, how="left")
    return summary


def consolidate_pipeline_outputs(df, quality_report):
    outputs = {
        "weather_cleaned":         df.copy(),
        "weather_dashboard_ready": create_dashboard_ready_dataset(df),
        "weather_city_summary":    create_city_summary(df),
        "weather_monthly_summary": create_monthly_summary(df),
        "weather_aqi_summary":     create_air_quality_summary(df),
        "data_quality_report":     quality_report,
    }

    # Only the dashboard-ready dataset is persisted to disk.
    # All other outputs remain in-memory and are visible in the notebook.
    save_csv(outputs["weather_dashboard_ready"], WEATHER_DASHBOARD_READY_PATH)

    return outputs
