import pandas as pd


def add_hemisphere(df):
    df = df.copy()
    if "latitude" in df.columns:
        df["hemisphere"] = df["latitude"].apply(
            lambda lat: "Northern" if pd.notna(lat) and lat >= 0 else "Southern"
        )
    return df


def validate_lat_lon(df):
    if "latitude" not in df.columns or "longitude" not in df.columns:
        return pd.Series(True, index=df.index)
    return (
        df["latitude"].between(-90, 90) &
        df["longitude"].between(-180, 180)
    )


def add_geospatial_region(df):
    return df
