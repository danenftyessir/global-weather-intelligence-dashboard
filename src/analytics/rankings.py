import pandas as pd

_CITY_COLS = ["country", "location_name"]


def _city_mean(df, metric, ascending=False, n=10, rename=None):
    cols = [c for c in _CITY_COLS if c in df.columns]
    if not cols or metric not in df.columns:
        return pd.DataFrame()
    result = (
        df.groupby(cols)[metric]
        .mean()
        .reset_index()
        .sort_values(metric, ascending=ascending)
        .head(n)
        .reset_index(drop=True)
    )
    if rename:
        result = result.rename(columns={metric: rename})
    return result


def get_top_hottest_cities(df, n=10):
    return _city_mean(df, "temperature_celsius", ascending=False, n=n, rename="avg_temperature_celsius")


def get_top_coldest_cities(df, n=10):
    return _city_mean(df, "temperature_celsius", ascending=True, n=n, rename="avg_temperature_celsius")


def get_top_polluted_cities(df, n=10):
    return _city_mean(df, "air_quality_us-epa-index", ascending=False, n=n, rename="avg_aqi")


def get_top_rainiest_cities(df, n=10):
    return _city_mean(df, "precip_mm", ascending=False, n=n, rename="avg_precip_mm")


def get_top_comfortable_cities(df, n=10):
    return _city_mean(df, "comfort_score", ascending=False, n=n, rename="avg_comfort_score")
