import pandas as pd
from src.config.constants import (
    AQI_LABELS,
    PM25_GOOD, PM25_MODERATE, PM25_UNHEALTHY_SENSITIVE,
    PM25_UNHEALTHY, PM25_VERY_UNHEALTHY,
    HIGH_POLLUTION_AQI_THRESHOLD,
)


def classify_us_epa_index(value):
    if pd.isna(value):
        return "Unknown"
    return AQI_LABELS.get(int(value), "Unknown")


def classify_pm25(value):
    if pd.isna(value):
        return "Unknown"
    if value <= PM25_GOOD:
        return "Good"
    if value <= PM25_MODERATE:
        return "Moderate"
    if value <= PM25_UNHEALTHY_SENSITIVE:
        return "Unhealthy for Sensitive Groups"
    if value <= PM25_UNHEALTHY:
        return "Unhealthy"
    if value <= PM25_VERY_UNHEALTHY:
        return "Very Unhealthy"
    return "Hazardous"


def classify_pm10(value):
    if pd.isna(value):
        return "Unknown"
    if value <= 54:
        return "Good"
    if value <= 154:
        return "Moderate"
    if value <= 254:
        return "Unhealthy for Sensitive Groups"
    if value <= 354:
        return "Unhealthy"
    if value <= 424:
        return "Very Unhealthy"
    return "Hazardous"


def detect_high_pollution(df):
    df = df.copy()
    col = "air_quality_us-epa-index"
    if col in df.columns:
        df["is_high_pollution"] = df[col] >= HIGH_POLLUTION_AQI_THRESHOLD
    else:
        df["is_high_pollution"] = False
    return df
