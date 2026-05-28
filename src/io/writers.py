from pathlib import Path


def save_csv(df, path, index=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=index)
    print(f"Saved: {path.name}  ({len(df):,} rows × {len(df.columns):,} columns)")
