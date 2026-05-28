import pandas as pd

_WEATHER_COLS = [
    "temperature_celsius", "humidity", "wind_kph",
    "pressure_mb", "precip_mm", "uv_index", "cloud",
]
_AQI_COLS = [
    "air_quality_PM2.5", "air_quality_PM10", "air_quality_us-epa-index",
    "air_quality_Carbon_Monoxide", "air_quality_Ozone",
    "air_quality_Nitrogen_dioxide", "air_quality_Sulphur_dioxide",
]


def calculate_weather_air_quality_correlation(df):
    weather = [c for c in _WEATHER_COLS if c in df.columns]
    aqi = [c for c in _AQI_COLS if c in df.columns]
    if not weather or not aqi:
        return pd.DataFrame()
    corr = df[weather + aqi].corr()
    return corr.loc[weather, aqi].round(3)


def prepare_scatter_analysis_data(df, x_col, y_col):
    if x_col not in df.columns or y_col not in df.columns:
        return pd.DataFrame()
    return df[[x_col, y_col]].dropna().reset_index(drop=True)
