import pandas as pd


def generate_global_insight_highlights(df):
    insights = {}

    if "temperature_celsius" in df.columns and "location_name" in df.columns:
        idx_hot = df["temperature_celsius"].idxmax()
        idx_cold = df["temperature_celsius"].idxmin()
        for key, idx in [("hottest_record", idx_hot), ("coldest_record", idx_cold)]:
            row = df.loc[idx]
            insights[key] = {
                "city": row.get("location_name", "N/A"),
                "country": row.get("country", "N/A"),
                "temperature_celsius": round(row["temperature_celsius"], 1),
            }

    aqi_col = "air_quality_us-epa-index"
    if aqi_col in df.columns and "location_name" in df.columns:
        city_aqi = (
            df.groupby(["country", "location_name"])[aqi_col]
            .mean()
            .reset_index()
        )
        worst = city_aqi.loc[city_aqi[aqi_col].idxmax()]
        insights["most_polluted_city"] = {
            "city": worst["location_name"],
            "country": worst["country"],
            "avg_aqi": round(worst[aqi_col], 2),
        }

    if "comfort_score" in df.columns and "location_name" in df.columns:
        city_comfort = (
            df.groupby(["country", "location_name"])["comfort_score"]
            .mean()
            .reset_index()
        )
        best = city_comfort.loc[city_comfort["comfort_score"].idxmax()]
        insights["most_comfortable_city"] = {
            "city": best["location_name"],
            "country": best["country"],
            "avg_comfort_score": round(best["comfort_score"], 3),
        }

    if "is_rainy_day" in df.columns:
        insights["total_rainy_day_records"] = int(df["is_rainy_day"].sum())
    if "is_extreme_heat" in df.columns:
        insights["total_extreme_heat_records"] = int(df["is_extreme_heat"].sum())

    return insights


def generate_city_insight_summary(df, city_name):
    if "location_name" not in df.columns:
        return {}
    city_df = df[df["location_name"] == city_name]
    if city_df.empty:
        return {"error": f"City '{city_name}' not found."}

    summary = {"city": city_name}
    for col, label in [
        ("temperature_celsius", "avg_temperature_celsius"),
        ("humidity", "avg_humidity"),
        ("precip_mm", "avg_precip_mm"),
        ("uv_index", "avg_uv_index"),
        ("comfort_score", "avg_comfort_score"),
        ("air_quality_us-epa-index", "avg_aqi"),
    ]:
        if col in city_df.columns:
            summary[label] = round(city_df[col].mean(), 2)
    return summary
