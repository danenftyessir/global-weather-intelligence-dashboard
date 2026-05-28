import pandas as pd
from src.config.constants import UV_LOW, UV_MODERATE, UV_HIGH, UV_VERY_HIGH, PRECIP_RAIN_THRESHOLD
from src.features.temporal_features import extract_date_parts
from src.features.weather_features import (
    classify_temperature, classify_humidity,
    classify_weather_condition, detect_extreme_weather,
)
from src.features.air_quality_features import (
    classify_us_epa_index, classify_pm25, detect_high_pollution,
)
from src.features.geospatial_features import add_hemisphere
from src.features.comfort_index import calculate_comfort_score, classify_comfort_score


def add_date_features(df):
    return extract_date_parts(df)


def add_temperature_category(df):
    df = df.copy()
    if "temperature_celsius" in df.columns:
        df["temperature_category"] = df["temperature_celsius"].apply(classify_temperature)
    if "humidity" in df.columns:
        df["humidity_category"] = df["humidity"].apply(classify_humidity)
    return df


def add_uv_risk_category(df):
    df = df.copy()

    def _uv_risk(val):
        if pd.isna(val):
            return "Unknown"
        if val <= UV_LOW:
            return "Low"
        if val <= UV_MODERATE:
            return "Moderate"
        if val <= UV_HIGH:
            return "High"
        if val <= UV_VERY_HIGH:
            return "Very High"
        return "Extreme"

    if "uv_index" in df.columns:
        df["uv_risk_category"] = df["uv_index"].apply(_uv_risk)
    return df


def add_air_quality_category(df):
    df = df.copy()
    if "air_quality_us-epa-index" in df.columns:
        df["aqi_category"] = df["air_quality_us-epa-index"].apply(classify_us_epa_index)
    if "air_quality_PM2.5" in df.columns:
        df["pm25_category"] = df["air_quality_PM2.5"].apply(classify_pm25)
    return df


def add_weather_group(df):
    df = df.copy()
    if "condition_text" in df.columns:
        df["weather_group"] = df["condition_text"].apply(classify_weather_condition)
    return df


def add_rain_indicator(df):
    df = df.copy()
    if "precip_mm" in df.columns:
        df["is_rainy_day"] = df["precip_mm"] >= PRECIP_RAIN_THRESHOLD
    else:
        df["is_rainy_day"] = False
    return df


def add_extreme_weather_indicators(df):
    df = detect_extreme_weather(df)
    df = detect_high_pollution(df)
    df = add_hemisphere(df)
    df = calculate_comfort_score(df)
    if "comfort_score" in df.columns:
        df["comfort_category"] = df["comfort_score"].apply(classify_comfort_score)
    return df
