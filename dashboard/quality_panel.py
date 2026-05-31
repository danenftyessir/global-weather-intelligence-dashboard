import pandas as pd
import streamlit as st
from dashboard.cards import render_kpi_row, compute_quality_kpis
from dashboard.theme import COLOR_DANGER, COLOR_INFO, COLOR_SUCCESS
from dashboard.icons import ICON_CLOUD_RAIN, ICON_FLAME, ICON_FACTORY, ICON_ALERT_TRIANGLE


_BOOL_FLAG_COLS = [
    "is_rainy_day",
    "is_extreme_heat",
    "is_high_pollution",
    "has_data_quality_issue",
]

_FLAG_LABELS = {
    "is_rainy_day": (ICON_CLOUD_RAIN, "Rainy Day Records", COLOR_INFO),
    "is_extreme_heat": (ICON_FLAME, "Extreme Heat Records", "#F97316"),
    "is_high_pollution": (ICON_FACTORY, "High Pollution Records", COLOR_DANGER),
    "has_data_quality_issue": (ICON_ALERT_TRIANGLE, "Quality Issue Records", COLOR_DANGER),
}


def render_quality_summary_cards(df: pd.DataFrame) -> None:
    kpis = compute_quality_kpis(df)
    render_kpi_row(kpis)


def render_quality_flag_breakdown(df: pd.DataFrame) -> None:
    available = [c for c in _BOOL_FLAG_COLS if c in df.columns]
    if not available:
        st.info("No quality flag columns found in current dataset.")
        return

    rows = []
    for col in available:
        icon, label, _ = _FLAG_LABELS.get(col, ("", col, "#9CA3AF"))
        count = int(df[col].sum()) if df[col].dtype == bool else int((df[col] == True).sum())  # noqa: E712
        pct = round(count / len(df) * 100, 1) if len(df) > 0 else 0.0
        rows.append({"Flag": label, "Count": count, "Percentage": f"{pct}%"})

    import pandas as pd
    summary_df = pd.DataFrame(rows)
    st.dataframe(summary_df, use_container_width=True, hide_index=True)
