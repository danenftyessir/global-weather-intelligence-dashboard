from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "GlobalWeatherRepository.csv"
INTERIM_DATA_PATH = DATA_DIR / "interim"
PROCESSED_DATA_PATH = DATA_DIR / "processed"

WEATHER_CLEANED_PATH = PROCESSED_DATA_PATH / "weather_cleaned.csv"
WEATHER_DASHBOARD_READY_PATH = PROCESSED_DATA_PATH / "weather_dashboard_ready.csv"
WEATHER_CITY_SUMMARY_PATH = PROCESSED_DATA_PATH / "weather_city_summary.csv"
WEATHER_MONTHLY_SUMMARY_PATH = PROCESSED_DATA_PATH / "weather_monthly_summary.csv"
WEATHER_AQI_SUMMARY_PATH = PROCESSED_DATA_PATH / "weather_aqi_summary.csv"
DATA_QUALITY_REPORT_PATH = PROCESSED_DATA_PATH / "data_quality_report.csv"
