import pandas as pd


_NON_NEGATIVE_COLS = [
    "humidity", "cloud", "uv_index",
    "visibility_km", "visibility_miles",
    "precip_mm", "precip_in",
    "air_quality_PM2.5", "air_quality_PM10",
    "air_quality_Carbon_Monoxide", "air_quality_Ozone",
    "air_quality_Nitrogen_dioxide", "air_quality_Sulphur_dioxide",
]


def standardize_column_names(df):
    df = df.copy()
    df.columns = df.columns.str.strip()
    return df


def remove_duplicate_records(df):
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before - len(df)
    print(f"Duplicates removed : {removed:,}  ({before:,} -> {len(df):,} rows)")
    return df


def clean_invalid_coordinates(df):
    df = df.copy()
    if "latitude" not in df.columns or "longitude" not in df.columns:
        return df
    valid_mask = (
        df["latitude"].between(-90, 90) &
        df["longitude"].between(-180, 180)
    )
    invalid_count = int((~valid_mask).sum())
    df.loc[~valid_mask, ["latitude", "longitude"]] = None
    print(f"Invalid coordinates nulled : {invalid_count:,} rows")
    return df


def handle_missing_values(df):
    df = df.copy()
    cat_cols = df.select_dtypes(include="object").columns
    df[cat_cols] = df[cat_cols].fillna("Unknown")
    return df


def clean_negative_weather_values(df):
    df = df.copy()
    for col in _NON_NEGATIVE_COLS:
        if col in df.columns:
            n = int((df[col] < 0).sum())
            if n > 0:
                print(f"  {col}: {n:,} negative values -> NaN")
                df.loc[df[col] < 0, col] = None
    return df


def clean_weather_condition_text(df):
    df = df.copy()
    if "condition_text" in df.columns:
        df["condition_text"] = df["condition_text"].str.strip().str.title()
    return df
