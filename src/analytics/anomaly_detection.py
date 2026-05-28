import pandas as pd

_FLAG_COLS = [
    "is_temperature_outlier", "is_wind_outlier", "is_gust_outlier",
    "is_pressure_outlier", "is_precipitation_outlier",
    "is_pm25_outlier", "is_pm10_invalid", "has_invalid_coordinate",
    "has_data_quality_issue",
]


def detect_weather_anomalies(df):
    available = [c for c in _FLAG_COLS[:-1] if c in df.columns]
    if not available:
        return pd.DataFrame()
    return df[df[available].any(axis=1)].copy()


def summarize_anomalies(df):
    available = [c for c in _FLAG_COLS if c in df.columns]
    if not available:
        return pd.DataFrame({"message": ["No quality flags found in dataframe."]})
    rows = [
        {
            "flag": flag,
            "count": int(df[flag].sum()),
            "pct": round(df[flag].sum() / len(df) * 100, 2) if len(df) > 0 else 0,
        }
        for flag in available
    ]
    return pd.DataFrame(rows).sort_values("count", ascending=False).reset_index(drop=True)
