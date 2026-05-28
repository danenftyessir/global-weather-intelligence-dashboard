import pandas as pd


def summarize_dataset_shape(df):
    return {"rows": len(df), "columns": len(df.columns), "column_names": df.columns.tolist()}


def summarize_missing_values(df):
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if missing.empty:
        return pd.DataFrame(columns=["column", "missing_count", "pct"])
    result = missing.reset_index()
    result.columns = ["column", "missing_count"]
    result["pct"] = (result["missing_count"] / len(df) * 100).round(2)
    return result.sort_values("missing_count", ascending=False).reset_index(drop=True)


def summarize_duplicates(df):
    n = int(df.duplicated().sum())
    return {"duplicate_rows": n, "pct": round(n / len(df) * 100, 2) if len(df) > 0 else 0}


def summarize_unique_locations(df):
    result = {}
    if "country" in df.columns:
        result["unique_countries"] = int(df["country"].nunique())
    if "location_name" in df.columns:
        result["unique_locations"] = int(df["location_name"].nunique())
    return result


def generate_data_profile(df):
    numeric_df = df.select_dtypes(include="number")
    cat_cols = df.select_dtypes(include="object").columns.tolist()

    profile = {
        "shape": summarize_dataset_shape(df),
        "missing_values": summarize_missing_values(df),
        "duplicates": summarize_duplicates(df),
        "unique_locations": summarize_unique_locations(df),
        "numeric_stats": numeric_df.describe().round(2),
        "categorical_distributions": {
            col: df[col].value_counts().head(10) for col in cat_cols
        },
    }
    return profile
