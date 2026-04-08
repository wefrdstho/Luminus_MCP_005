"""
📊 Trend Agent — Analyzes weather patterns and trends

Looks at forecast data to identify concerning patterns
like continuous rain, rising temperatures, increasing wind, etc.
"""


def analyze_trends(weather_data: dict) -> dict:
    """
    Analyze weather forecast data for trends.
    Returns: { rain_trend, temp_trend, wind_trend, alerts, risk_factors }
    """
    forecast = weather_data.get("forecast", [])

    if not forecast:
        return {
            "rain_trend": "unknown",
            "temp_trend": "unknown",
            "wind_trend": "unknown",
            "alerts": [],
            "risk_factors": [],
            "continuous_rain_hours": 0,
            "total_expected_rain": 0,
            "max_wind": 0,
        }

    # === Rain Analysis ===
    rain_values = [entry.get("rain_3h", 0) for entry in forecast]
    total_rain = sum(rain_values)
    rainy_periods = sum(1 for r in rain_values if r > 0)
    continuous_rain = _longest_streak(rain_values, lambda x: x > 0)
    heavy_rain_periods = sum(1 for r in rain_values if r > 7)

    if total_rain > 50:
        rain_trend = "severe"
    elif total_rain > 25:
        rain_trend = "heavy"
    elif total_rain > 10:
        rain_trend = "moderate"
    elif total_rain > 0:
        rain_trend = "light"
    else:
        rain_trend = "dry"

    # === Temperature Analysis ===
    temps = [entry.get("temp", 25) for entry in forecast]
    avg_temp = sum(temps) / len(temps)
    max_temp = max(temps)
    min_temp = min(temps)
    temp_rising = temps[-1] > temps[0] + 3 if len(temps) > 1 else False

    if max_temp > 42:
        temp_trend = "extreme_heat"
    elif max_temp > 38:
        temp_trend = "hot"
    elif min_temp < 5:
        temp_trend = "cold"
    elif temp_rising:
        temp_trend = "rising"
    else:
        temp_trend = "normal"

    # === Wind Analysis ===
    wind_speeds = [entry.get("wind_speed", 0) for entry in forecast]
    max_wind = max(wind_speeds)
    avg_wind = sum(wind_speeds) / len(wind_speeds)

    if max_wind > 20:
        wind_trend = "dangerous"
    elif max_wind > 12:
        wind_trend = "strong"
    elif max_wind > 6:
        wind_trend = "moderate"
    else:
        wind_trend = "calm"

    # === Generate Alerts ===
    alerts = []
    risk_factors = []

    if rain_trend in ["severe", "heavy"]:
        alerts.append("⚠️ Heavy rainfall expected — flood risk elevated")
        risk_factors.append("heavy_rain")

    if continuous_rain * 3 > 12:  # More than 12 hours continuous rain
        alerts.append("🌧️ Continuous rain expected for 12+ hours")
        risk_factors.append("continuous_rain")

    if heavy_rain_periods > 3:
        alerts.append("🌊 Multiple periods of heavy rain — waterlogging likely")
        risk_factors.append("waterlogging")

    if wind_trend in ["dangerous", "strong"]:
        alerts.append("💨 High wind speeds detected — storm conditions possible")
        risk_factors.append("high_wind")

    if temp_trend == "extreme_heat":
        alerts.append("🔥 Extreme heat expected — heatstroke risk")
        risk_factors.append("extreme_heat")

    if temp_trend == "cold":
        alerts.append("🥶 Very cold conditions expected")
        risk_factors.append("cold_wave")

    return {
        "rain_trend": rain_trend,
        "temp_trend": temp_trend,
        "wind_trend": wind_trend,
        "alerts": alerts,
        "risk_factors": risk_factors,
        "continuous_rain_hours": continuous_rain * 3,
        "total_expected_rain": round(total_rain, 1),
        "max_wind": round(max_wind, 1),
        "avg_temp": round(avg_temp, 1),
        "max_temp": round(max_temp, 1),
        "rainy_periods": rainy_periods,
        "total_forecast_periods": len(forecast),
    }


def _longest_streak(values: list, condition) -> int:
    """Find the longest consecutive streak where condition is true."""
    max_streak = 0
    current = 0
    for v in values:
        if condition(v):
            current += 1
            max_streak = max(max_streak, current)
        else:
            current = 0
    return max_streak
