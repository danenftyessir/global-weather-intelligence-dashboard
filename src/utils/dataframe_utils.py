import pandas as pd


def safe_filter_date(df: pd.DataFrame, start_date, end_date) -> pd.DataFrame:
    if "date" not in df.columns:
        return df
    mask = (df["date"] >= start_date) & (df["date"] <= end_date)
    result = df[mask]
    return result if not result.empty else df


def safe_filter_multiselect(df: pd.DataFrame, column: str, values: list) -> pd.DataFrame:
    if not values or column not in df.columns:
        return df
    return df[df[column].isin(values)]


def get_sorted_unique(df: pd.DataFrame, column: str) -> list:
    if column not in df.columns:
        return []
    return sorted(df[column].dropna().unique().tolist())


def coerce_bool_column(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if column not in df.columns:
        return df
    if df[column].dtype == object:
        df = df.copy()
        df[column] = df[column].map({"True": True, "False": False}).fillna(False).astype(bool)
    else:
        df = df.copy()
        df[column] = df[column].fillna(False).astype(bool)
    return df


def assert_required_columns(df: pd.DataFrame, required: list, context: str = "") -> bool:
    missing = [c for c in required if c not in df.columns]
    if missing:
        import streamlit as st
        label = f"[{context}] " if context else ""
        st.warning(f"{label}Missing columns: {missing}")
        return False
    return True
