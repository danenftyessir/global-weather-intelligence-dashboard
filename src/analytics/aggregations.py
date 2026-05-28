import pandas as pd


def aggregate_monthly_weather(df, metric):
    group_cols = [c for c in ["year", "month", "month_name", "country", "location_name"] if c in df.columns]
    if not group_cols or metric not in df.columns:
        return pd.DataFrame()
    return df.groupby(group_cols)[metric].mean().reset_index(name=f"avg_{metric}")


def aggregate_city_weather(df):
    group_cols = [c for c in ["country", "location_name"] if c in df.columns]
    if not group_cols:
        return pd.DataFrame()
    numeric_cols = df.select_dtypes(include="number").columns.difference(group_cols).tolist()
    return df.groupby(group_cols)[numeric_cols].mean().reset_index()


def aggregate_country_weather(df):
    if "country" not in df.columns:
        return pd.DataFrame()
    numeric_cols = df.select_dtypes(include="number").columns.difference(["country"]).tolist()
    return df.groupby("country")[numeric_cols].mean().reset_index()
