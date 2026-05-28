import pandas as pd
from src.config.constants import (
    COMFORT_WEIGHT_TEMP, COMFORT_WEIGHT_HUMIDITY,
    COMFORT_WEIGHT_UV, COMFORT_WEIGHT_PRECIP, COMFORT_WEIGHT_AQI,
)


def _temp_score(t):
    if pd.isna(t):
        return 0.5
    if 18 <= t <= 24:
        return 1.0
    if 10 <= t < 18 or 24 < t <= 30:
        return 0.7
    if 5 <= t < 10 or 30 < t <= 35:
        return 0.4
    return 0.1


def _humidity_score(h):
    if pd.isna(h):
        return 0.5
    if 40 <= h <= 60:
        return 1.0
    if 30 <= h < 40 or 60 < h <= 70:
        return 0.7
    if 20 <= h < 30 or 70 < h <= 80:
        return 0.4
    return 0.2


def _uv_score(uv):
    if pd.isna(uv):
        return 0.5
    if uv <= 2:
        return 1.0
    if uv <= 5:
        return 0.8
    if uv <= 7:
        return 0.6
    if uv <= 10:
        return 0.3
    return 0.1


def _precip_score(p):
    if pd.isna(p):
        return 0.5
    if p == 0:
        return 1.0
    if p <= 2:
        return 0.7
    if p <= 10:
        return 0.4
    return 0.1


def _aqi_score(aqi):
    if pd.isna(aqi):
        return 0.5
    if aqi <= 1:
        return 1.0
    if aqi <= 2:
        return 0.7
    if aqi <= 3:
        return 0.4
    return 0.1


def calculate_comfort_score(df):
    df = df.copy()
    t = df["temperature_celsius"].apply(_temp_score) if "temperature_celsius" in df.columns else pd.Series(0.5, index=df.index)
    h = df["humidity"].apply(_humidity_score) if "humidity" in df.columns else pd.Series(0.5, index=df.index)
    uv = df["uv_index"].apply(_uv_score) if "uv_index" in df.columns else pd.Series(0.5, index=df.index)
    p = df["precip_mm"].apply(_precip_score) if "precip_mm" in df.columns else pd.Series(0.5, index=df.index)
    aqi = df["air_quality_us-epa-index"].apply(_aqi_score) if "air_quality_us-epa-index" in df.columns else pd.Series(0.5, index=df.index)

    df["comfort_score"] = (
        COMFORT_WEIGHT_TEMP * t
        + COMFORT_WEIGHT_HUMIDITY * h
        + COMFORT_WEIGHT_UV * uv
        + COMFORT_WEIGHT_PRECIP * p
        + COMFORT_WEIGHT_AQI * aqi
    ).round(3)
    return df


def classify_comfort_score(score):
    if pd.isna(score):
        return "Unknown"
    if score >= 0.8:
        return "Very Comfortable"
    if score >= 0.6:
        return "Comfortable"
    if score >= 0.4:
        return "Moderate"
    if score >= 0.2:
        return "Uncomfortable"
    return "Very Uncomfortable"
