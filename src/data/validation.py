import pandas as pd
from src.config.constants import WIND_MAX, PRESSURE_MIN, PRESSURE_MAX


_FLAG_META = {
    "is_temperature_outlier":    ("temperature_celsius",       "high",   "Outside global record range [-89, 60] °C"),
    "is_wind_outlier":           ("wind_kph",                  "medium", f"Exceeds {WIND_MAX} kph"),
    "is_gust_outlier":           ("gust_kph",                  "medium", f"Exceeds {WIND_MAX} kph"),
    "is_pressure_outlier":       ("pressure_mb",               "medium", f"Outside [{PRESSURE_MIN}, {PRESSURE_MAX}] mb"),
    "is_precipitation_outlier":  ("precip_mm",                 "low",    "Exceeds 500 mm in a single reading"),
    "is_pm25_outlier":           ("air_quality_PM2.5",         "medium", "Exceeds 1000 µg/m³"),
    "is_pm10_invalid":           ("air_quality_PM10",          "high",   "Negative value (physically impossible)"),
    "has_invalid_coordinate":    ("latitude, longitude",       "high",   "NaN after coordinate cleaning"),
    "has_data_quality_issue":    ("multiple",                  "high",   "Any flag above is True"),
}


def validate_temperature_range(df):
    if "temperature_celsius" in df.columns:
        return df["temperature_celsius"].between(-89, 60)
    return pd.Series(True, index=df.index)


def validate_wind_speed_range(df):
    flags = pd.Series(False, index=df.index)
    for col in ["wind_kph", "gust_kph"]:
        if col in df.columns:
            flags |= df[col] > WIND_MAX
    return ~flags


def validate_pressure_range(df):
    if "pressure_mb" in df.columns:
        return df["pressure_mb"].between(PRESSURE_MIN, PRESSURE_MAX)
    return pd.Series(True, index=df.index)


def validate_air_quality_range(df):
    valid = pd.Series(True, index=df.index)
    if "air_quality_PM10" in df.columns:
        valid &= df["air_quality_PM10"] >= 0
    if "air_quality_PM2.5" in df.columns:
        valid &= df["air_quality_PM2.5"] <= 1000
    return valid


def generate_quality_flags(df):
    df = df.copy()

    if "temperature_celsius" in df.columns:
        df["is_temperature_outlier"] = ~df["temperature_celsius"].between(-89, 60)
    else:
        df["is_temperature_outlier"] = False

    if "wind_kph" in df.columns:
        df["is_wind_outlier"] = df["wind_kph"] > WIND_MAX
    else:
        df["is_wind_outlier"] = False

    if "gust_kph" in df.columns:
        df["is_gust_outlier"] = df["gust_kph"] > WIND_MAX
    else:
        df["is_gust_outlier"] = False

    if "pressure_mb" in df.columns:
        df["is_pressure_outlier"] = ~df["pressure_mb"].between(PRESSURE_MIN, PRESSURE_MAX)
    else:
        df["is_pressure_outlier"] = False

    if "precip_mm" in df.columns:
        df["is_precipitation_outlier"] = df["precip_mm"] > 500
    else:
        df["is_precipitation_outlier"] = False

    if "air_quality_PM2.5" in df.columns:
        df["is_pm25_outlier"] = df["air_quality_PM2.5"] > 1000
    else:
        df["is_pm25_outlier"] = False

    if "air_quality_PM10" in df.columns:
        df["is_pm10_invalid"] = df["air_quality_PM10"] < 0
    else:
        df["is_pm10_invalid"] = False

    if "latitude" in df.columns and "longitude" in df.columns:
        df["has_invalid_coordinate"] = df["latitude"].isna() | df["longitude"].isna()
    else:
        df["has_invalid_coordinate"] = False

    row_flags = [
        "is_temperature_outlier", "is_wind_outlier", "is_gust_outlier",
        "is_pressure_outlier", "is_precipitation_outlier",
        "is_pm25_outlier", "is_pm10_invalid", "has_invalid_coordinate",
    ]
    df["has_data_quality_issue"] = df[row_flags].any(axis=1)

    return df


def generate_quality_report(df):
    rows = []
    for flag, (affected_cols, severity, description) in _FLAG_META.items():
        if flag in df.columns:
            count = int(df[flag].sum())
            rows.append({
                "check_name": flag,
                "issue_count": count,
                "pct_affected": round(count / len(df) * 100, 2) if len(df) > 0 else 0,
                "affected_columns": affected_cols,
                "severity": severity,
                "description": description,
            })
    return pd.DataFrame(rows)
