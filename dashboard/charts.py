import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.analytics.aggregations import aggregate_monthly_weather
from dashboard.theme import (
    apply_chart_theme, get_metric_label, get_metric_color, get_metric_colorscale,
    AQI_COLORS, AQI_ORDER, PRIMARY_ACCENT, TEXT_SECONDARY,
)

_MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_MONTH_MAP = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
              7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}


def plot_horizontal_bar_ranking(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color: str = None,
    max_rows: int = 10,
) -> go.Figure | None:
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return None
    color = color or PRIMARY_ACCENT
    data = df.head(max_rows).copy()
    data = data.sort_values(x_col, ascending=True)

    fig = px.bar(
        data,
        x=x_col,
        y=y_col,
        orientation="h",
        title=title,
        color_discrete_sequence=[color],
    )
    fig.update_traces(
        hovertemplate=f"<b>%{{y}}</b><br>{get_metric_label(x_col)}: %{{x:.2f}}<extra></extra>"
    )
    fig.update_layout(
        showlegend=False,
        xaxis_title=get_metric_label(x_col),
        yaxis_title=None,
        margin=dict(l=0, r=10, t=40, b=0),
    )
    apply_chart_theme(fig)
    return fig


def plot_time_series(
    df: pd.DataFrame,
    metric: str,
    city_col: str = "location_name",
    max_cities: int = 5,
) -> go.Figure | None:
    if df.empty or metric not in df.columns or "date" not in df.columns:
        return None

    group_cols = ["date", city_col]
    if "country" in df.columns and city_col != "country":
        group_cols = ["date", city_col, "country"]

    agg = df.groupby(group_cols)[metric].mean().reset_index()
    agg = agg.sort_values("date")

    cities = agg[city_col].unique()
    if len(cities) > max_cities:
        cities = cities[:max_cities]
        agg = agg[agg[city_col].isin(cities)]

    metric_label = get_metric_label(metric)
    color = get_metric_color(metric)

    color_seq = px.colors.qualitative.Set2 if len(cities) > 1 else [color]

    hover_extra = "<br>Country: %{customdata[0]}" if "country" in agg.columns else ""
    fig = px.line(
        agg,
        x="date",
        y=metric,
        color=city_col,
        title=f"{metric_label} Over Time",
        labels={metric: metric_label, "date": "Date", city_col: "City"},
        color_discrete_sequence=color_seq,
        custom_data=["country"] if "country" in agg.columns else None,
    )
    fig.update_traces(
        hovertemplate=f"<b>%{{x}}</b><br>{metric_label}: %{{y:.2f}}{hover_extra}<extra>%{{fullData.name}}</extra>"
    )
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title=metric_label,
        legend_title="City",
        margin=dict(l=0, r=0, t=40, b=0),
    )
    apply_chart_theme(fig)
    return fig


def plot_city_comparison_line(
    df: pd.DataFrame,
    metric: str,
    cities: list,
) -> go.Figure | None:
    if df.empty or metric not in df.columns or not cities:
        return None
    filtered = df[df["location_name"].isin(cities)]
    if filtered.empty:
        return None
    return plot_time_series(filtered, metric, city_col="location_name", max_cities=len(cities))


def plot_monthly_heatmap(
    df: pd.DataFrame,
    metric: str,
) -> go.Figure | None:
    if df.empty or metric not in df.columns:
        return None

    monthly = aggregate_monthly_weather(df, metric)
    if monthly.empty:
        return None

    avg_col = f"avg_{metric}"
    if avg_col not in monthly.columns:
        return None

    city_counts = df["location_name"].value_counts()
    top_cities = city_counts.head(30).index.tolist()
    monthly = monthly[monthly["location_name"].isin(top_cities)]

    # Build chronological period labels respecting the actual date range
    has_year = "year" in monthly.columns
    if has_year:
        monthly["period_label"] = (
            monthly["month"].map(_MONTH_MAP).fillna(monthly["month"].astype(str))
            + " " + monthly["year"].astype(int).astype(str)
        )
        sort_cols = ["year", "month"]
    else:
        monthly["period_label"] = monthly["month"].map(_MONTH_MAP).fillna(monthly["month"].astype(str))
        sort_cols = ["month"]

    period_order = (
        monthly[sort_cols + ["period_label"]]
        .drop_duplicates()
        .sort_values(sort_cols)["period_label"]
        .tolist()
    )

    pivot = (
        monthly.groupby(["location_name", "period_label"])[avg_col]
        .mean()
        .reset_index()
    )
    pivot_table = pivot.pivot(index="location_name", columns="period_label", values=avg_col)
    ordered_cols = [c for c in period_order if c in pivot_table.columns]
    pivot_table = pivot_table[ordered_cols]

    colorscale = get_metric_colorscale(metric)
    metric_label = get_metric_label(metric)

    fig = go.Figure(
        data=go.Heatmap(
            z=pivot_table.values,
            x=pivot_table.columns.tolist(),
            y=pivot_table.index.tolist(),
            colorscale=colorscale,
            hoverongaps=False,
            hovertemplate="<b>%{y}</b><br>Period: %{x}<br>" + metric_label + ": %{z:.2f}<extra></extra>",
            colorbar=dict(title=metric_label, thickness=14),
        )
    )
    tick_size = max(8, min(11, int(300 / max(len(pivot_table), 1))))
    x_tick_size = max(7, min(10, int(600 / max(len(ordered_cols), 1))))
    fig.update_layout(
        title=f"Monthly {metric_label} by City",
        xaxis_title="Period",
        yaxis_title=None,
        height=max(350, len(pivot_table) * 20 + 100),
        margin=dict(l=0, r=0, t=40, b=60),
    )
    fig.update_xaxes(tickangle=-45, tickfont=dict(size=x_tick_size))
    fig.update_yaxes(tickfont=dict(size=tick_size))
    apply_chart_theme(fig)
    return fig


def plot_aqi_category_distribution(df: pd.DataFrame) -> go.Figure | None:
    if df.empty or "aqi_category" not in df.columns:
        return None

    counts = df["aqi_category"].value_counts().reset_index()
    counts.columns = ["aqi_category", "count"]

    ordered = [c for c in AQI_ORDER if c in counts["aqi_category"].values]
    other = counts[~counts["aqi_category"].isin(ordered)]
    counts_ordered = pd.DataFrame({"aqi_category": ordered})
    counts_ordered = counts_ordered.merge(counts, on="aqi_category", how="left").fillna(0)
    if not other.empty:
        counts_ordered = pd.concat([counts_ordered, other], ignore_index=True)

    counts_ordered["color"] = counts_ordered["aqi_category"].map(AQI_COLORS).fillna("#9CA3AF")

    fig = go.Figure(
        go.Bar(
            x=counts_ordered["count"],
            y=counts_ordered["aqi_category"],
            orientation="h",
            marker_color=counts_ordered["color"].tolist(),
            hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>",
        )
    )
    fig.update_layout(
        title="AQI Category Distribution",
        xaxis_title="Number of Records",
        yaxis_title=None,
        showlegend=False,
        margin=dict(l=0, r=10, t=40, b=0),
    )
    apply_chart_theme(fig)
    return fig


def plot_scatter_weather_vs_aqi(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
) -> go.Figure | None:
    required = [x_col, y_col, "aqi_category", "location_name", "country"]
    available = [c for c in required if c in df.columns]
    if x_col not in available or y_col not in available:
        return None

    scatter_df = df[[c for c in required if c in df.columns]].dropna(subset=[x_col, y_col])
    if scatter_df.empty:
        return None

    sampled = False
    if len(scatter_df) > 10000:
        scatter_df = scatter_df.sample(5000, random_state=42)
        sampled = True

    x_label = get_metric_label(x_col)
    y_label = get_metric_label(y_col)

    aqi_cats = scatter_df["aqi_category"].unique() if "aqi_category" in scatter_df.columns else []
    color_map = {cat: AQI_COLORS.get(cat, "#9CA3AF") for cat in aqi_cats}

    hover_cols = {}
    if "location_name" in scatter_df.columns:
        hover_cols["location_name"] = True
    if "country" in scatter_df.columns:
        hover_cols["country"] = True

    fig = px.scatter(
        scatter_df,
        x=x_col,
        y=y_col,
        color="aqi_category" if "aqi_category" in scatter_df.columns else None,
        color_discrete_map=color_map,
        category_orders={"aqi_category": AQI_ORDER},
        opacity=0.65,
        title=f"{x_label} vs {y_label}",
        labels={x_col: x_label, y_col: y_label},
        hover_data=hover_cols if hover_cols else None,
    )
    fig.update_layout(
        xaxis_title=x_label,
        yaxis_title=y_label,
        legend_title="AQI Category",
        margin=dict(l=0, r=0, t=40, b=0),
    )
    apply_chart_theme(fig)

    # OLS trendline via numpy (no statsmodels dependency)
    x_vals = scatter_df[x_col].values
    y_vals = scatter_df[y_col].values
    mask = np.isfinite(x_vals) & np.isfinite(y_vals)
    if mask.sum() >= 3:
        coeffs = np.polyfit(x_vals[mask], y_vals[mask], 1)
        x_line = np.linspace(x_vals[mask].min(), x_vals[mask].max(), 300)
        y_line = np.polyval(coeffs, x_line)
        slope_sign = "↑" if coeffs[0] > 0 else "↓"
        fig.add_trace(go.Scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            name=f"Trendline OLS ({slope_sign} slope: {coeffs[0]:.4f})",
            line=dict(color="#1E293B", width=2.5, dash="dash"),
            hovertemplate=(
                f"<b>Trendline OLS</b><br>"
                f"Slope: {coeffs[0]:.4f}<br>"
                f"Intercept: {coeffs[1]:.4f}<extra></extra>"
            ),
        ))

    return fig, sampled


def plot_hemisphere_comparison(
    df: pd.DataFrame,
    metric: str,
) -> go.Figure | None:
    if df.empty or metric not in df.columns or "hemisphere" not in df.columns:
        return None
    if "year" not in df.columns or "month" not in df.columns:
        return None

    agg = (
        df.groupby(["hemisphere", "year", "month"])[metric]
        .mean()
        .reset_index()
    )
    if agg.empty:
        return None

    agg["period_label"] = (
        agg["month"].map(_MONTH_MAP).fillna(agg["month"].astype(str))
        + " " + agg["year"].astype(int).astype(str)
    )
    period_order = (
        agg[["year", "month", "period_label"]]
        .drop_duplicates()
        .sort_values(["year", "month"])["period_label"]
        .tolist()
    )
    agg["period_label"] = pd.Categorical(agg["period_label"], categories=period_order, ordered=True)
    agg = agg.sort_values(["hemisphere", "period_label"])

    metric_label = get_metric_label(metric)
    hemi_colors = {"Northern": "#F59E0B", "Southern": "#06B6D4"}

    fig = go.Figure()
    for hemi in sorted(agg["hemisphere"].dropna().unique()):
        hdf = agg[agg["hemisphere"] == hemi]
        color = hemi_colors.get(hemi, PRIMARY_ACCENT)
        fig.add_trace(go.Scatter(
            x=hdf["period_label"].tolist(),
            y=hdf[metric].tolist(),
            mode="lines+markers",
            name=f"{hemi} Hemisphere",
            line=dict(color=color, width=2.5, shape="spline"),
            marker=dict(size=4),
            hovertemplate=f"<b>{hemi}</b><br>%{{x}}<br>{metric_label}: %{{y:.2f}}<extra></extra>",
        ))

    fig.update_layout(
        title=f"Monthly {metric_label} Trend by Hemisphere",
        xaxis_title="Period",
        yaxis_title=metric_label,
        height=420,
        margin=dict(l=0, r=0, t=40, b=70),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    fig.update_xaxes(tickangle=-45)
    apply_chart_theme(fig)
    return fig


def plot_yoy_seasonal(
    df: pd.DataFrame,
    metric: str,
) -> go.Figure | None:
    if df.empty or metric not in df.columns:
        return None
    if "year" not in df.columns or "month" not in df.columns:
        return None

    agg = df.groupby(["year", "month"])[metric].mean().reset_index()
    if agg.empty:
        return None

    agg["month_label"] = agg["month"].map(_MONTH_MAP)
    agg = agg.sort_values(["year", "month"])

    metric_label = get_metric_label(metric)
    years = sorted(agg["year"].dropna().unique())

    palette = [
        "#2563EB", "#F59E0B", "#10B981", "#EF4444",
        "#8B5CF6", "#06B6D4", "#F97316", "#EC4899",
    ]

    def _hex_rgba(hex_color: str, alpha: float = 0.12) -> str:
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgba({r},{g},{b},{alpha})"

    fig = go.Figure()
    for i, year in enumerate(years):
        ydf = agg[agg["year"] == year].sort_values("month")
        months = ydf["month_label"].tolist()
        values = ydf[metric].tolist()
        if not months:
            continue
        # Close the polygon loop
        months_closed = months + [months[0]]
        values_closed = values + [values[0]]
        color = palette[i % len(palette)]
        fig.add_trace(go.Scatterpolar(
            r=values_closed,
            theta=months_closed,
            mode="lines+markers",
            name=str(int(year)),
            line=dict(color=color, width=2.5),
            marker=dict(size=5),
            fill="toself",
            fillcolor=_hex_rgba(color, 0.10),
            hovertemplate=f"<b>{int(year)}</b><br>%{{theta}}<br>{metric_label}: %{{r:.2f}}<extra></extra>",
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                showticklabels=True,
                tickfont=dict(size=9, color="#6B7280"),
                gridcolor="#F3F4F6",
                linecolor="#E5E7EB",
            ),
            angularaxis=dict(
                direction="clockwise",
                rotation=90,
                categoryorder="array",
                categoryarray=_MONTH_ORDER,
                tickfont=dict(size=11, color="#374151"),
                gridcolor="#F3F4F6",
                linecolor="#E5E7EB",
            ),
            bgcolor="#FFFFFF",
        ),
        title=f"Year-over-Year Seasonal Pattern: {metric_label}",
        height=480,
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", title="Year"),
        paper_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color="#111827"),
    )
    return fig


def plot_anomaly_summary_bar(anomaly_summary_df: pd.DataFrame) -> go.Figure | None:
    if anomaly_summary_df is None or anomaly_summary_df.empty:
        return None
    if "message" in anomaly_summary_df.columns:
        return None
    if "flag" not in anomaly_summary_df.columns or "count" not in anomaly_summary_df.columns:
        return None

    data = anomaly_summary_df[anomaly_summary_df["count"] > 0]
    if data.empty:
        return None

    fig = px.bar(
        data,
        x="count",
        y="flag",
        orientation="h",
        title="Quality Flag Summary",
        labels={"count": "Record Count", "flag": "Flag"},
        color_discrete_sequence=["#EF4444"],
        text="pct",
    )
    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>",
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=0, r=40, t=40, b=0),
    )
    apply_chart_theme(fig)
    return fig
