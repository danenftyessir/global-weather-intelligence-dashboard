import pandas as pd
from src.config.paths import WEATHER_DASHBOARD_READY_PATH

_BOOL_COLS = ["is_rainy_day", "is_extreme_heat", "is_high_pollution", "has_data_quality_issue"]
_INT_COLS = ["air_quality_us-epa-index", "year", "month", "week", "day"]


def load_dashboard_data() -> pd.DataFrame:
    df = pd.read_csv(WEATHER_DASHBOARD_READY_PATH)

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date

    if "last_updated" in df.columns:
        df["last_updated"] = pd.to_datetime(df["last_updated"], errors="coerce")

    for col in _BOOL_COLS:
        if col not in df.columns:
            continue
        if df[col].dtype == object:
            df[col] = df[col].map({"True": True, "False": False}).fillna(False).astype(bool)
        else:
            df[col] = df[col].fillna(False).astype(bool)

    for col in _INT_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    return df
