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

    monthly["month_short"] = monthly["month"].map(_MONTH_MAP)
    pivot = (
        monthly.groupby(["location_name", "month"])[avg_col]
        .mean()
        .reset_index()
    )
    pivot_table = pivot.pivot(index="location_name", columns="month", values=avg_col)
    pivot_table = pivot_table.reindex(columns=sorted(pivot_table.columns))
    pivot_table.columns = [_MONTH_MAP.get(c, str(c)) for c in pivot_table.columns]
    ordered_cols = [m for m in _MONTH_ORDER if m in pivot_table.columns]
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
            hovertemplate="<b>%{y}</b><br>Month: %{x}<br>" + metric_label + ": %{z:.2f}<extra></extra>",
            colorbar=dict(title=metric_label, thickness=14),
        )
    )
    fig.update_layout(
        title=f"Monthly {metric_label} by City",
        xaxis_title="Month",
        yaxis_title=None,
        height=max(350, len(pivot_table) * 20 + 100),
        margin=dict(l=0, r=0, t=40, b=0),
    )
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

    if sampled:
        pass  # caller adds st.caption

    return fig, sampled


def plot_hemisphere_comparison(
    df: pd.DataFrame,
    metric: str,
) -> go.Figure | None:
    if df.empty or metric not in df.columns or "hemisphere" not in df.columns:
        return None

    hemi_agg = (
        df.groupby("hemisphere")[metric]
        .mean()
        .reset_index()
        .rename(columns={metric: f"avg_{metric}"})
    )
    if hemi_agg.empty:
        return None

    metric_label = get_metric_label(metric)
    color = get_metric_color(metric)

    fig = px.bar(
        hemi_agg,
        x="hemisphere",
        y=f"avg_{metric}",
        title=f"Avg {metric_label}: Northern vs Southern Hemisphere",
        labels={"hemisphere": "Hemisphere", f"avg_{metric}": f"Avg {metric_label}"},
        color_discrete_sequence=[color],
    )
    fig.update_traces(
        hovertemplate="<b>%{x}</b><br>" + metric_label + ": %{y:.2f}<extra></extra>"
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=40, b=0),
    )
    apply_chart_theme(fig)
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
