import pandas as pd
from pathlib import Path


def acquire_weather_data(raw_path):
    raw_path = Path(raw_path)
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw data file not found: {raw_path}")
    df = pd.read_csv(raw_path, low_memory=False)
    print(f"Loaded: {raw_path.name}  ({len(df):,} rows × {len(df.columns):,} columns)")
    return df
