import math
import pandas as pd
from src.config.constants import AQI_LABELS

_DASH = "—"


def _is_missing(value) -> bool:
    if value is None:
        return True
    try:
        return math.isnan(float(value))
    except (TypeError, ValueError):
        return False


def fmt_temperature(value) -> str:
    if _is_missing(value):
        return _DASH
    return f"{float(value):.1f}°C"


def fmt_percent(value) -> str:
    if _is_missing(value):
        return _DASH
    return f"{float(value):.1f}%"


def fmt_float(value, decimals: int = 1) -> str:
    if _is_missing(value):
        return _DASH
    return f"{float(value):.{decimals}f}"


def fmt_integer(value) -> str:
    if _is_missing(value):
        return _DASH
    return f"{int(value):,}"


def fmt_aqi_index(value) -> str:
    if _is_missing(value):
        return _DASH
    idx = int(round(float(value)))
    label = AQI_LABELS.get(idx, "Unknown")
    return f"{idx} ({label})"


def fmt_pm25(value) -> str:
    if _is_missing(value):
        return _DASH
    return f"{float(value):.1f} µg/m³"
