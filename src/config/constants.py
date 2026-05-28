# ── Temperature thresholds (°C) ──────────────────────────────────────────────
TEMP_FREEZING = 0
TEMP_COLD = 10
TEMP_MILD = 20
TEMP_WARM = 30
TEMP_HOT = 35
TEMP_EXTREME_HEAT = 40

TEMPERATURE_LABELS = ["Freezing", "Cold", "Mild", "Warm", "Hot", "Extreme Heat"]

# ── Humidity thresholds (%) ───────────────────────────────────────────────────
HUMIDITY_DRY = 30
HUMIDITY_COMFORTABLE = 60
HUMIDITY_HUMID = 80

HUMIDITY_LABELS = ["Dry", "Comfortable", "Humid", "Very Humid"]

# ── UV index thresholds ───────────────────────────────────────────────────────
UV_LOW = 3
UV_MODERATE = 6
UV_HIGH = 8
UV_VERY_HIGH = 11

UV_RISK_LABELS = ["Low", "Moderate", "High", "Very High", "Extreme"]

# ── US EPA AQI index categories (1–6) ────────────────────────────────────────
AQI_LABELS = {
    1: "Good",
    2: "Moderate",
    3: "Unhealthy for Sensitive Groups",
    4: "Unhealthy",
    5: "Very Unhealthy",
    6: "Hazardous",
}

# ── PM2.5 thresholds (µg/m³) ─────────────────────────────────────────────────
PM25_GOOD = 12
PM25_MODERATE = 35.4
PM25_UNHEALTHY_SENSITIVE = 55.4
PM25_UNHEALTHY = 150.4
PM25_VERY_UNHEALTHY = 250.4

PM25_LABELS = ["Good", "Moderate", "Unhealthy for Sensitive Groups", "Unhealthy", "Very Unhealthy", "Hazardous"]

# ── Precipitation thresholds (mm) ────────────────────────────────────────────
PRECIP_RAIN_THRESHOLD = 0.1  # minimum mm to count as a rainy day

# ── Coordinate bounds ────────────────────────────────────────────────────────
LAT_MIN = -90
LAT_MAX = 90
LON_MIN = -180
LON_MAX = 180

# ── Pressure bounds (mb) ─────────────────────────────────────────────────────
PRESSURE_MIN = 870
PRESSURE_MAX = 1084

# ── Wind bounds (kph) ────────────────────────────────────────────────────────
WIND_MAX = 400

# ── Comfort score weights ─────────────────────────────────────────────────────
COMFORT_WEIGHT_TEMP = 0.35
COMFORT_WEIGHT_HUMIDITY = 0.20
COMFORT_WEIGHT_UV = 0.15
COMFORT_WEIGHT_PRECIP = 0.15
COMFORT_WEIGHT_AQI = 0.15

COMFORT_LABELS = ["Very Uncomfortable", "Uncomfortable", "Moderate", "Comfortable", "Very Comfortable"]

# ── Extreme weather thresholds ────────────────────────────────────────────────
EXTREME_HEAT_THRESHOLD = TEMP_HOT        # °C
HIGH_POLLUTION_AQI_THRESHOLD = 3         # US EPA index ≥ 3 = Unhealthy for Sensitive Groups
