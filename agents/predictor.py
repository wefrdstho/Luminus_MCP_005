"""
🔮 Predictor Agent — Forecast-based Risk Prediction (SAFE + SMART)
"""

def _safe_float(val, default=0):
    try:
        return float(val)
    except:
        return default


def predict_risk(weather: dict, trends: dict) -> dict:
    try:
        forecast = (weather or {}).get("forecast", [])

        rain_total = 0
        high_wind = False

        for entry in forecast[:8]:  # next ~24 hours
            rain_total += _safe_float(entry.get("rain_3h", 0))

            wind = _safe_float(entry.get("wind_speed", 0))
            if wind > 12:
                high_wind = True

        # === Trend awareness ===
        risk_factors = (trends or {}).get("risk_factors", [])

        prediction = "Stable conditions expected"
        risk_level = "LOW"

        if rain_total > 30 or "heavy_rain" in risk_factors:
            prediction = "High risk of flooding in next 24 hours"
            risk_level = "HIGH"

        elif rain_total > 15 or "continuous_rain" in risk_factors:
            prediction = "Moderate flood risk due to continuous rainfall"
            risk_level = "MEDIUM"

        elif high_wind or "high_wind" in risk_factors:
            prediction = "Potential risk due to strong wind conditions"
            risk_level = "MEDIUM"

        # Combine signals
        if high_wind and rain_total > 15:
            prediction += " combined with strong winds"

        return {
            "prediction": prediction,
            "risk_level": risk_level,
            "rain_total_next_24h": round(rain_total, 1),
            "wind_risk": high_wind,
        }

    except Exception as e:
        print(f"[Predictor] Error: {e}")

        return {
            "prediction": "Unable to predict risk",
            "risk_level": "LOW",
            "rain_total_next_24h": 0,
            "wind_risk": False,
        }