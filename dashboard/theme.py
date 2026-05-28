import streamlit as st
import plotly.graph_objects as go

# ── Base / Neutral ────────────────────────────────────────────────────────────
BACKGROUND_PRIMARY = "#FFFFFF"
BACKGROUND_SECONDARY = "#F8FAFC"
TEXT_PRIMARY = "#111827"
TEXT_SECONDARY = "#6B7280"
TEXT_MUTED = "#9CA3AF"
PRIMARY_ACCENT = "#334155"
PRIMARY_ACCENT_SOFT = "#64748B"
INTERACTIVE_ACCENT = "#2563EB"
BORDER = "#E5E7EB"

# ── Weather metric colors ─────────────────────────────────────────────────────
COLOR_TEMPERATURE = "#F59E0B"
COLOR_HUMIDITY = "#06B6D4"
COLOR_PRECIPITATION = "#3B82F6"
COLOR_WIND = "#64748B"
COLOR_UV_INDEX = "#A855F7"
COLOR_COMFORT = "#10B981"

# ── AQI semantic colors ───────────────────────────────────────────────────────
AQI_COLORS = {
    "Good": "#22C55E",
    "Moderate": "#EAB308",
    "Unhealthy for Sensitive Groups": "#F97316",
    "Unhealthy": "#EF4444",
    "Very Unhealthy": "#DC2626",
    "Hazardous": "#7F1D1D",
}

AQI_ORDER = [
    "Good",
    "Moderate",
    "Unhealthy for Sensitive Groups",
    "Unhealthy",
    "Very Unhealthy",
    "Hazardous",
]

# ── Status / alert colors ─────────────────────────────────────────────────────
COLOR_INFO = "#2563EB"
COLOR_SUCCESS = "#16A34A"
COLOR_WARNING = "#D97706"
COLOR_DANGER = "#DC2626"

# ── Metric color + label lookups ──────────────────────────────────────────────
METRIC_COLORS = {
    "temperature_celsius": COLOR_TEMPERATURE,
    "humidity": COLOR_HUMIDITY,
    "precip_mm": COLOR_PRECIPITATION,
    "wind_kph": COLOR_WIND,
    "uv_index": COLOR_UV_INDEX,
    "comfort_score": COLOR_COMFORT,
    "air_quality_PM2.5": "#EF4444",
    "air_quality_PM10": "#DC2626",
    "air_quality_us-epa-index": "#F97316",
    "pressure_mb": PRIMARY_ACCENT_SOFT,
    "feels_like_celsius": COLOR_TEMPERATURE,
    "visibility_km": "#94A3B8",
    "gust_kph": COLOR_WIND,
}

METRIC_LABELS = {
    "temperature_celsius": "Temperature (°C)",
    "humidity": "Humidity (%)",
    "precip_mm": "Precipitation (mm)",
    "wind_kph": "Wind Speed (km/h)",
    "uv_index": "UV Index",
    "comfort_score": "Comfort Score",
    "air_quality_PM2.5": "PM2.5 (µg/m³)",
    "air_quality_PM10": "PM10 (µg/m³)",
    "air_quality_us-epa-index": "US EPA AQI Index",
    "pressure_mb": "Pressure (mb)",
    "feels_like_celsius": "Feels Like (°C)",
    "visibility_km": "Visibility (km)",
    "gust_kph": "Gust Speed (km/h)",
}

# ── Color scale per metric (for maps) ────────────────────────────────────────
METRIC_COLORSCALES = {
    "temperature_celsius": "RdYlBu_r",
    "feels_like_celsius": "RdYlBu_r",
    "humidity": "Blues",
    "precip_mm": "Blues",
    "air_quality_PM2.5": "Reds",
    "air_quality_PM10": "Reds",
    "air_quality_us-epa-index": "Reds",
    "comfort_score": "Greens",
    "uv_index": "Purples",
    "wind_kph": "Greys",
    "gust_kph": "Greys",
}


def apply_chart_theme(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        font_family="Inter, sans-serif",
        paper_bgcolor=BACKGROUND_PRIMARY,
        plot_bgcolor=BACKGROUND_PRIMARY,
        title_font_size=16,
        title_font_color=TEXT_PRIMARY,
        legend_bgcolor=BACKGROUND_PRIMARY,
        legend_bordercolor=BORDER,
        legend_borderwidth=1,
    )
    fig.update_xaxes(gridcolor="#F3F4F6", gridwidth=1, linecolor=BORDER, zerolinecolor="#F3F4F6")
    fig.update_yaxes(gridcolor="#F3F4F6", gridwidth=1, linecolor=BORDER, zerolinecolor="#F3F4F6")
    return fig


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
            box-sizing: border-box;
        }

        /* Equal-height KPI cards — only targets rows that contain .kpi-card */
        [data-testid="stHorizontalBlock"]:has(.kpi-card) {
            align-items: stretch;
        }
        [data-testid="stHorizontalBlock"]:has(.kpi-card)
            > [data-testid="stColumn"] > div {
            display: flex;
            flex-direction: column;
            height: 100%;
        }
        [data-testid="stHorizontalBlock"]:has(.kpi-card)
            [data-testid="stMarkdownContainer"] {
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        [data-testid="stHorizontalBlock"]:has(.kpi-card) .kpi-card {
            flex: 1;
        }

        .kpi-value {
            font-size: 28px;
            font-weight: 700;
            color: #111827;
            line-height: 1.2;
            margin-top: 4px;
        }

        .kpi-label {
            font-size: 12px;
            color: #6B7280;
            margin-top: 4px;
            font-weight: 400;
        }

        .kpi-help {
            font-size: 11px;
            color: #9CA3AF;
            margin-top: 2px;
        }

        .insight-card {
            background: #F8FAFC;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 16px;
            height: 100%;
        }

        .insight-category {
            font-size: 12px;
            color: #6B7280;
            margin-bottom: 4px;
        }

        .insight-city {
            font-size: 16px;
            font-weight: 700;
            color: #111827;
            margin-bottom: 2px;
        }

        .insight-value {
            font-size: 20px;
            font-weight: 700;
            margin-top: 4px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_aqi_color(category: str) -> str:
    return AQI_COLORS.get(category, TEXT_MUTED)


def get_metric_color(metric: str) -> str:
    return METRIC_COLORS.get(metric, PRIMARY_ACCENT)


def get_metric_label(metric: str) -> str:
    return METRIC_LABELS.get(metric, metric.replace("_", " ").title())


def get_metric_colorscale(metric: str) -> str:
    return METRIC_COLORSCALES.get(metric, "Viridis")
