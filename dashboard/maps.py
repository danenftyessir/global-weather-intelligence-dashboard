import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.analytics.aggregations import aggregate_city_weather
from dashboard.theme import apply_chart_theme, get_metric_label, get_metric_colorscale, METRIC_LABELS


def plot_global_weather_map(
    df: pd.DataFrame,
    metric: str = "temperature_celsius",
) -> go.Figure | None:
    if df.empty:
        return None

    city_agg = aggregate_city_weather(df)
    if city_agg.empty or metric not in city_agg.columns:
        return None

    city_agg = city_agg.dropna(subset=["latitude", "longitude"])
    if city_agg.empty:
        return None

    mode_condition = (
        df.groupby(["country", "location_name"])["condition_text"]
        .agg(lambda x: x.mode().iloc[0] if not x.mode().empty else "Unknown")
        .reset_index()
        .rename(columns={"condition_text": "mode_condition"})
    )
    mode_aqi = (
        df.groupby(["country", "location_name"])["aqi_category"]
        .agg(lambda x: x.mode().iloc[0] if not x.mode().empty else "Unknown")
        .reset_index()
        .rename(columns={"aqi_category": "mode_aqi_category"})
    ) if "aqi_category" in df.columns else None

    city_agg = city_agg.merge(mode_condition, on=["country", "location_name"], how="left")
    if mode_aqi is not None:
        city_agg = city_agg.merge(mode_aqi, on=["country", "location_name"], how="left")
    else:
        city_agg["mode_aqi_category"] = "Unknown"

    metric_label = get_metric_label(metric)
    colorscale = get_metric_colorscale(metric)

    city_agg["hover_temp"] = city_agg["temperature_celsius"].round(1).astype(str) + " °C" if "temperature_celsius" in city_agg.columns else "N/A"
    city_agg["hover_metric"] = city_agg[metric].round(2).astype(str)

    fig = px.scatter_mapbox(
        city_agg,
        lat="latitude",
        lon="longitude",
        color=metric,
        size_max=14,
        hover_name="location_name",
        hover_data={
            "country": True,
            "hover_metric": True,
            "hover_temp": True,
            "mode_condition": True,
            "mode_aqi_category": True,
            "latitude": False,
            "longitude": False,
            metric: False,
        },
        labels={
            "hover_metric": metric_label,
            "hover_temp": "Avg Temp",
            "mode_condition": "Condition",
            "mode_aqi_category": "AQI Category",
        },
        color_continuous_scale=colorscale,
        mapbox_style="carto-positron",
        zoom=1,
        title=f"Global {metric_label} by City",
    )

    fig.update_traces(marker=dict(size=8, opacity=0.85))
    fig.update_layout(
        height=500,
        margin=dict(l=0, r=0, t=40, b=0),
        coloraxis_colorbar=dict(
            title=metric_label,
            thickness=14,
            len=0.6,
        ),
    )
    apply_chart_theme(fig)
    return fig
