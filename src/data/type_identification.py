import pandas as pd
from src.config.schema import NUMERIC_COLUMNS, CATEGORICAL_COLUMNS, DATETIME_COLUMNS, GEOSPATIAL_COLUMNS


def identify_column_types(df):
    return {
        "numeric": [c for c in NUMERIC_COLUMNS if c in df.columns],
        "categorical": [c for c in CATEGORICAL_COLUMNS if c in df.columns],
        "datetime": [c for c in DATETIME_COLUMNS if c in df.columns],
        "geospatial": [c for c in GEOSPATIAL_COLUMNS if c in df.columns],
        "unclassified": [
            c for c in df.columns
            if c not in NUMERIC_COLUMNS
            and c not in CATEGORICAL_COLUMNS
            and c not in DATETIME_COLUMNS
        ],
    }


def convert_datetime_columns(df):
    df = df.copy()
    for col in DATETIME_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def enforce_numeric_columns(df, numeric_columns):
    df = df.copy()
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def enforce_categorical_columns(df, categorical_columns):
    df = df.copy()
    for col in categorical_columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df
