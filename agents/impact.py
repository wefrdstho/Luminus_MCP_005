"""
⚠️ Impact Agent — Determines severity level of the emergency

Combines emergency type, weather conditions, and trend data
to produce LOW / MEDIUM / HIGH / CRITICAL severity.
"""


SEVERITY_WEIGHTS = {
    "Flood":      {"base": 7, "rain_boost": True, "wind_boost": False},
    "Earthquake": {"base": 9, "rain_boost": False, "wind_boost": False},
    "Fire":       {"base": 8, "rain_boost": False, "wind_boost": True},
    "Accident":   {"base": 6, "rain_boost": True, "wind_boost": False},
    "Storm":      {"base": 7, "rain_boost": True, "wind_boost": True},
    "Medical":    {"base": 8, "rain_boost": False, "wind_boost": False},
    "Landslide":  {"base": 8, "rain_boost": True, "wind_boost": False},
    "Drought":    {"base": 5, "rain_boost": False, "wind_boost": False},
    "Travel Query": {"base": 2, "rain_boost": True, "wind_boost": True},
    "General":    {"base": 1, "rain_boost": False, "wind_boost": False},
}


def assess_impact(
    emergency_type: str,
    weather_data: dict,
    trend_data: dict,
    is_sos: bool = False
) -> dict:
    """
    Assess the overall impact / severity.
    Returns: { severity, score, level_num, reasons, color }
    """
    config = SEVERITY_WEIGHTS.get(emergency_type, SEVERITY_WEIGHTS["General"])
    score = config["base"]
    reasons = []

    # === Weather boosts ===
    current = weather_data.get("current", {})

    if config["rain_boost"]:
        rain = current.get("rain_1h", 0)
        if rain > 10:
            score += 3
            reasons.append(f"Very heavy current rainfall ({rain}mm/h)")
        elif rain > 5:
            score += 2
            reasons.append(f"Heavy current rainfall ({rain}mm/h)")
        elif rain > 1:
            score += 1
            reasons.append(f"Ongoing rainfall ({rain}mm/h)")

    if config["wind_boost"]:
        wind = current.get("wind_speed", 0)
        if wind > 15:
            score += 2
            reasons.append(f"Dangerous wind speed ({wind}m/s)")
        elif wind > 8:
            score += 1
            reasons.append(f"Strong winds ({wind}m/s)")

    # === Trend boosts ===
    risk_factors = trend_data.get("risk_factors", [])

    if "heavy_rain" in risk_factors:
        score += 2
        reasons.append("Heavy rain forecasted ahead")
    if "continuous_rain" in risk_factors:
        score += 1
        reasons.append("Continuous rain expected (12+ hrs)")
    if "high_wind" in risk_factors:
        score += 1
        reasons.append("High winds forecasted")
    if "extreme_heat" in risk_factors:
        score += 1
        reasons.append("Extreme heat conditions")
    if "waterlogging" in risk_factors:
        score += 1
        reasons.append("Waterlogging risk detected")

    # === SOS boost ===
    if is_sos:
        score += 3
        reasons.append("SOS activated — immediate emergency")

    # === Determine severity level ===
    score = min(score, 15)  # Cap at 15

    if score >= 12:
        severity = "CRITICAL"
        color = "#ff1744"
        level_num = 4
    elif score >= 8:
        severity = "HIGH"
        color = "#ff5722"
        level_num = 3
    elif score >= 5:
        severity = "MEDIUM"
        color = "#ff9800"
        level_num = 2
    else:
        severity = "LOW"
        color = "#4caf50"
        level_num = 1

    return {
        "severity": severity,
        "score": score,
        "level_num": level_num,
        "reasons": reasons,
        "color": color,
        "emergency_type": emergency_type,
    }
