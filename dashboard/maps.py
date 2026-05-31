import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.analytics.aggregations import aggregate_city_weather, aggregate_country_weather
from dashboard.theme import apply_chart_theme, get_metric_label, get_metric_colorscale, METRIC_LABELS

_MONTH_MAP = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
              7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
_MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_GEO_LAYOUT = dict(
    showframe=False,
    showcoastlines=True,
    coastlinecolor="#D1D5DB",
    showland=True,
    landcolor="#F9FAFB",
    showocean=True,
    oceancolor="#EFF6FF",
    showlakes=False,
    showcountries=True,
    countrycolor="#E5E7EB",
    projection=dict(type="natural earth"),
)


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


def plot_choropleth_map(
    df: pd.DataFrame,
    metric: str = "temperature_celsius",
    date_label: str = None,
) -> go.Figure | None:
    if df.empty or "country" not in df.columns:
        return None

    country_agg = aggregate_country_weather(df)
    if country_agg.empty or metric not in country_agg.columns:
        return None

    metric_label = get_metric_label(metric)
    colorscale = get_metric_colorscale(metric)
    title = f"Global {metric_label} by Country"
    if date_label:
        title += f" — {date_label}"

    fig = px.choropleth(
        country_agg,
        locations="country",
        locationmode="country names",
        color=metric,
        color_continuous_scale=colorscale,
        title=title,
        labels={metric: metric_label},
        hover_name="country",
        hover_data={metric: ":.2f"},
    )
    fig.update_layout(
        height=500,
        margin=dict(l=0, r=0, t=40, b=0),
        coloraxis_colorbar=dict(title=metric_label, thickness=14, len=0.6),
        geo=_GEO_LAYOUT,
    )
    apply_chart_theme(fig)
    return fig


def plot_choropleth_animated(
    df: pd.DataFrame,
    metric: str = "temperature_celsius",
    freq: str = "day",
) -> go.Figure | None:
    if df.empty or "country" not in df.columns or metric not in df.columns:
        return None

    if freq == "day":
        if "date" not in df.columns:
            return None
        agg = df.groupby(["country", "date"])[metric].mean().reset_index()
        if agg.empty:
            return None
        agg = agg.sort_values(["date", "country"])
        date_order = sorted(agg["date"].unique())
        agg["period_label"] = agg["date"].astype(str)
        period_order = [str(d) for d in date_order]
        anim_title = f"Global {get_metric_label(metric)} by Country"
    else:
        if "month" not in df.columns:
            return None
        has_year = "year" in df.columns
        group_cols = ["country", "year", "month"] if has_year else ["country", "month"]
        agg = df.groupby(group_cols)[metric].mean().reset_index()
        if agg.empty:
            return None
        if has_year:
            agg["period_label"] = (
                agg["month"].map(_MONTH_MAP).fillna(agg["month"].astype(str))
                + " " + agg["year"].astype(int).astype(str)
            )
            sort_cols = ["year", "month"]
        else:
            agg["period_label"] = agg["month"].map(_MONTH_MAP).fillna(agg["month"].astype(str))
            sort_cols = ["month"]
        agg = agg.sort_values(sort_cols + ["country"])
        period_order = (
            agg[sort_cols + ["period_label"]]
            .drop_duplicates()
            .sort_values(sort_cols)["period_label"]
            .tolist()
        )
        anim_title = f"Global {get_metric_label(metric)} by Country — Monthly Animation (▶ Play)"

    agg["period_label"] = pd.Categorical(agg["period_label"], categories=period_order, ordered=True)

    metric_label = get_metric_label(metric)
    colorscale = get_metric_colorscale(metric)
    vmin = agg[metric].quantile(0.02)
    vmax = agg[metric].quantile(0.98)

    fig = px.choropleth(
        agg,
        locations="country",
        locationmode="country names",
        color=metric,
        animation_frame="period_label",
        color_continuous_scale=colorscale,
        range_color=[vmin, vmax],
        title=anim_title,
        labels={metric: metric_label, "period_label": "Date"},
        hover_name="country",
        hover_data={metric: ":.2f", "period_label": False},
    )
    fig.update_layout(
        height=540,
        margin=dict(l=0, r=0, t=40, b=0),
        coloraxis_colorbar=dict(title=metric_label, thickness=14, len=0.6),
        geo=_GEO_LAYOUT,
    )
    # Clean hover: show only country name and metric value
    clean_tmpl = f"<b>%{{hovertext}}</b><br>{metric_label}: %{{z:.2f}}<extra></extra>"
    fig.update_traces(hovertemplate=clean_tmpl)
    for frame in fig.frames:
        for trace in frame.data:
            trace.hovertemplate = clean_tmpl
    apply_chart_theme(fig)
    return fig
