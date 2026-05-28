import pandas as pd


def extract_date_parts(df):
    df = df.copy()
    if "last_updated" not in df.columns:
        return df
    dt = pd.to_datetime(df["last_updated"], errors="coerce")
    df["date"] = dt.dt.date
    df["year"] = dt.dt.year
    df["month"] = dt.dt.month
    df["month_name"] = dt.dt.strftime("%B")
    df["week"] = dt.dt.isocalendar().week.astype("Int64")
    df["day"] = dt.dt.day
    return df


def add_season_feature(df):
    return df


def add_time_coverage_features(df):
    return df
