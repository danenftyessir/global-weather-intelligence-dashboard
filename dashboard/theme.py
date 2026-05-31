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

METRIC_DESCRIPTIONS = {
    "temperature_celsius": "Average air temperature (°C). Positive = warm/hot, negative = cold/freezing.",
    "humidity": "Relative air humidity (%). 0% = very dry, 100% = fully saturated.",
    "precip_mm": "Precipitation (mm). Total water accumulated on the surface per period.",
    "wind_kph": "Average wind speed (km/h). Strong wind > 50 km/h.",
    "uv_index": "UV Index: 0–2 low, 3–5 moderate, 6–7 high, 8–10 very high, ≥11 extreme.",
    "comfort_score": "Comfort score (0–1). Composite of temperature, humidity, UV, rain, and AQI.",
    "air_quality_PM2.5": "PM2.5: fine particles ⌀ < 2.5 µm. Harmful to lungs if > 12 µg/m³.",
    "air_quality_PM10": "PM10: coarse particles ⌀ < 10 µm. Affects upper respiratory tract.",
    "air_quality_us-epa-index": "US EPA AQI: 1=Good, 2=Moderate, 3=Unhealthy (sensitive), 4=Unhealthy, 5=Very Unhealthy, 6=Hazardous.",
    "pressure_mb": "Atmospheric pressure (millibars). Sea-level average = 1013.25 mb.",
    "feels_like_celsius": "Apparent temperature (°C). Accounts for wind chill and humidity effects.",
    "visibility_km": "Visibility (km). Low = fog/smoke, high = clear air.",
    "gust_kph": "Peak instantaneous wind gust speed (km/h).",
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

        /* Sticky header label */
        [data-testid="stHeader"] {
            display: flex;
            align-items: center;
            justify-content: center;
        }
        [data-testid="stHeader"]::before {
            content: "Global Weather Intelligence Dashboard";
            position: absolute;
            left: 50%;
            transform: translateX(-50%);
            font-size: 13px;
            font-weight: 400;
            color: #6B7280;
            font-family: 'Inter', sans-serif;
            white-space: nowrap;
        }

        /* Hide sidebar entirely */
        [data-testid="stSidebar"],
        [data-testid="stSidebarNav"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Page title dropdown navigation */
        .page-nav-dropdown {
            display: inline-block;
            position: relative;
            margin-bottom: 24px;
            margin-left: -4px;
        }
        .page-nav-title {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-size: 36px;
            font-weight: 700;
            color: #111827;
            letter-spacing: -0.5px;
            cursor: pointer;
            list-style: none;
            padding: 6px 12px 6px 0;
            background: transparent;
            user-select: none;
            border-radius: 10px;
            transition: box-shadow 0.18s ease;
        }
        .page-nav-title::-webkit-details-marker { display: none; }
        .page-nav-title::marker { display: none; }
        .page-nav-title:hover {
            box-shadow: 0 4px 16px rgba(0,0,0,0.10), 0 2px 6px rgba(0,0,0,0.06);
        }
        .page-nav-arrow {
            font-size: 28px;
            color: #9CA3AF;
            transition: transform 0.18s ease;
            line-height: 1;
        }
        .page-nav-dropdown[open] .page-nav-arrow {
            transform: rotate(180deg);
        }
        .page-nav-menu {
            position: absolute;
            top: calc(100% + 6px);
            left: 0;
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.12), 0 2px 8px rgba(0,0,0,0.07);
            overflow: hidden;
            z-index: 999;
            min-width: 220px;
        }
        .page-nav-item {
            display: block;
            padding: 12px 20px;
            font-size: 15px;
            font-weight: 500;
            color: #374151;
            text-decoration: none !important;
            transition: background 0.14s ease, color 0.14s ease;
        }
        .page-nav-item:hover {
            background: #F1F5F9;
            color: #111827;
        }

        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
            box-sizing: border-box;
            min-height: 110px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        /* Equal-height KPI cards */
        [data-testid="stHorizontalBlock"]:has(.kpi-card) {
            align-items: stretch;
        }
        [data-testid="stHorizontalBlock"]:has(.kpi-card)
            > [data-testid="stColumn"] {
            display: flex;
            flex-direction: column;
        }
        [data-testid="stHorizontalBlock"]:has(.kpi-card)
            > [data-testid="stColumn"] > div,
        [data-testid="stHorizontalBlock"]:has(.kpi-card)
            > [data-testid="stColumn"] > div > div {
            flex: 1;
            display: flex;
            flex-direction: column;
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
            min-height: 110px;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        /* Equal-height insight cards */
        [data-testid="stHorizontalBlock"]:has(.insight-card) {
            align-items: stretch;
        }
        [data-testid="stHorizontalBlock"]:has(.insight-card)
            > [data-testid="stColumn"] {
            display: flex;
            flex-direction: column;
        }
        [data-testid="stHorizontalBlock"]:has(.insight-card)
            > [data-testid="stColumn"] > div,
        [data-testid="stHorizontalBlock"]:has(.insight-card)
            > [data-testid="stColumn"] > div > div {
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        [data-testid="stHorizontalBlock"]:has(.insight-card)
            [data-testid="stMarkdownContainer"] {
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        [data-testid="stHorizontalBlock"]:has(.insight-card) .insight-card {
            flex: 1;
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
