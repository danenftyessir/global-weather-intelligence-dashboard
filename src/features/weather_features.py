import pandas as pd
from src.config.constants import (
    TEMP_FREEZING, TEMP_COLD, TEMP_MILD, TEMP_WARM, TEMP_HOT,
    HUMIDITY_DRY, HUMIDITY_COMFORTABLE, HUMIDITY_HUMID,
    EXTREME_HEAT_THRESHOLD,
)


def classify_temperature(value):
    if pd.isna(value):
        return "Unknown"
    if value < TEMP_FREEZING:
        return "Freezing"
    if value < TEMP_COLD:
        return "Cold"
    if value < TEMP_MILD:
        return "Mild"
    if value < TEMP_WARM:
        return "Warm"
    if value < TEMP_HOT:
        return "Hot"
    return "Extreme Heat"


def classify_humidity(value):
    if pd.isna(value):
        return "Unknown"
    if value < HUMIDITY_DRY:
        return "Dry"
    if value < HUMIDITY_COMFORTABLE:
        return "Comfortable"
    if value < HUMIDITY_HUMID:
        return "Humid"
    return "Very Humid"


def classify_weather_condition(condition_text):
    if pd.isna(condition_text):
        return "Unknown"
    text = str(condition_text).lower()
    if any(w in text for w in ["thunder", "storm", "tornado"]):
        return "Stormy"
    if any(w in text for w in ["rain", "drizzle", "shower"]):
        return "Rainy"
    if any(w in text for w in ["snow", "sleet", "blizzard", "ice", "freezing"]):
        return "Snowy"
    if any(w in text for w in ["fog", "mist", "haze"]):
        return "Foggy"
    if any(w in text for w in ["cloud", "overcast"]):
        return "Cloudy"
    if any(w in text for w in ["sunny", "clear"]):
        return "Clear"
    return "Other"


def detect_extreme_weather(df):
    df = df.copy()
    if "temperature_celsius" in df.columns:
        df["is_extreme_heat"] = df["temperature_celsius"] >= EXTREME_HEAT_THRESHOLD
    else:
        df["is_extreme_heat"] = False
    return df
