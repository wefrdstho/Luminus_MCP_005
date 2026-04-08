"""
🧠 Decision Agent — CONTEXT-AWARE VERSION (UPGRADED)
"""

import json
import os
import math

_CAMPS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "relief_camps.json")


def _load_camps() -> list:
    try:
        with open(_CAMPS_PATH, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"[Decision] Failed loading camps: {e}")
        return []


def _haversine(lat1, lon1, lat2, lon2) -> float:
    try:
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)
        return R * 2 * math.asin(math.sqrt(a))
    except:
        return 9999


def _find_nearest_camps(lat: float, lon: float, emergency_type: str, count: int = 3) -> list:
    camps = _load_camps()
    if not camps:
        return []

    safe_camps = []

    for camp in camps:
        try:
            clat = camp.get("lat")
            clon = camp.get("lon")

            if clat is None or clon is None:
                continue

            distance = round(_haversine(lat, lon, clat, clon), 2)

            safe_camps.append({
                **camp,
                "distance_km": distance,
                "effective_distance": distance * 0.5 if camp.get("type") == emergency_type else distance
            })

        except Exception:
            continue

    safe_camps.sort(key=lambda c: c.get("effective_distance", 9999))
    return safe_camps[:count]


# 🎯 Advice Map
ADVICE_MAP = {
    "Flood": {"LOW": "Monitor water levels", "MEDIUM": "Avoid low-lying areas", "HIGH": "Move to higher ground", "CRITICAL": "Evacuate immediately"},
    "Fire": {"LOW": "Stay alert", "MEDIUM": "Avoid area", "HIGH": "Evacuate", "CRITICAL": "Call emergency"},
    "Medical": {"LOW": "Monitor", "MEDIUM": "Seek advice", "HIGH": "Go hospital", "CRITICAL": "Call ambulance"},
    "Accident": {"LOW": "Monitor", "MEDIUM": "Seek help", "HIGH": "Immediate care needed", "CRITICAL": "Call ambulance"},
    "Theft": {"LOW": "Stay alert", "MEDIUM": "Report suspicious activity", "HIGH": "Contact police", "CRITICAL": "Call police immediately"},
    "Travel": {"LOW": "Safe to travel", "MEDIUM": "Check conditions", "HIGH": "Travel with caution", "CRITICAL": "Avoid travel"},
    "General": {"LOW": "Stay safe", "MEDIUM": "Be cautious", "HIGH": "Take precautions", "CRITICAL": "Seek help"}
}

# 🎯 Context-based helplines
EMERGENCY_BY_TYPE = {
    "Theft": {"Police": "100"},
    "Crime": {"Police": "100"},
    "Accident": {"Ambulance": "108"},
    "Medical": {"Ambulance": "108"},
    "Fire": {"Fire": "101"},
    "Flood": {"Emergency": "112"},
}


# 🎯 Context-based safety steps
SAFETY_STEPS_MAP = {
    "Theft": [
        "Call police immediately",
        "Do not confront the thief",
        "Note suspect details",
    ],
    "Accident": [
        "Call ambulance",
        "Check breathing",
        "Do not move injured person",
    ],
    "Medical": [
        "Call ambulance",
        "Provide first aid if trained",
        "Stay with patient",
    ],
    "Flood": [
        "Move to higher ground",
        "Avoid waterlogged areas",
        "Follow official alerts",
    ],
    "Travel": [
        "Check weather before travel",
        "Carry essentials",
        "Plan safe route",
    ],
}


def make_decision(
    analysis: dict,
    location: dict,
    weather: dict,
    trends: dict,
    impact: dict,
    is_sos: bool = False,
    prediction: dict = None,
    state: str = "SAFE"
) -> dict:

    try:
        emergency_type = (analysis or {}).get("type", "General")
        severity = (impact or {}).get("severity", "LOW")

        # 🎯 Advice
        type_advice = ADVICE_MAP.get(emergency_type) or ADVICE_MAP.get("General", {})
        advice = type_advice.get(severity, "Stay safe")

        lat = (location or {}).get("lat") or 12.9716
        lon = (location or {}).get("lon") or 77.5946

        nearest_camps = _find_nearest_camps(lat, lon, emergency_type)

        should_alert = severity in ["HIGH", "CRITICAL"] or is_sos

        map_link = f"https://www.google.com/maps?q={lat},{lon}"

        prediction_text = (prediction or {}).get("prediction", "")
        predicted_risk = (prediction or {}).get("risk_level", "LOW")

        priority = "IMMEDIATE ACTION REQUIRED" if state == "ONGOING" else "Monitor Situation"

        # 🔥 Context-aware helplines
        helplines = EMERGENCY_BY_TYPE.get(emergency_type, {}) if should_alert else {}

        # 🔥 Context-aware safety steps
        safety_steps = SAFETY_STEPS_MAP.get(
            emergency_type,
            [
                "Stay calm",
                "Follow local authorities",
                "Call emergency services if needed",
            ],
        )

        # 🔥 Weather ONLY when relevant
        weather_summary = None
        if emergency_type in ["Flood", "Travel", "Storm", "Rain"]:
            weather_summary = {
                "description": (weather or {}).get("current", {}).get("description", "N/A"),
                "temp": (weather or {}).get("current", {}).get("temp", "N/A"),
                "humidity": (weather or {}).get("current", {}).get("humidity", "N/A"),
                "rain": (weather or {}).get("current", {}).get("rain_1h", 0),
            }

        return {
            "emergency_type": emergency_type,
            "severity": severity,
            "severity_color": (impact or {}).get("color", "#4caf50"),
            "severity_score": (impact or {}).get("score", 0),

            "state": state,
            "prediction": prediction_text,
            "predicted_risk": predicted_risk,
            "priority": priority,

            "advice": advice,
            "safety_steps": safety_steps,

            "should_alert": should_alert,
            "alert_message": f"🚨 {emergency_type} ({severity}) at {(location or {}).get('display_name', 'Unknown')}" if should_alert else None,

            "nearest_camps": [
                {
                    "name": c.get("name", "Unknown"),
                    "distance_km": c.get("distance_km", 0),
                    "address": c.get("address", "N/A"),
                    "facilities": c.get("facilities", []),
                    "contact": c.get("contact", ""),
                    "map_link": f"https://www.google.com/maps?q={c.get('lat')},{c.get('lon')}"
                }
                for c in nearest_camps
            ],

            "map_link": f"https://www.google.com/maps?q={lat},{lon}",

            "helplines": helplines,
            "weather_summary": weather_summary,

            "trend_alerts": (trends or {}).get("alerts", []),
            "location": (location or {}).get("display_name", "Unknown"),
            "is_sos": is_sos,
            "analysis_summary": (analysis or {}).get("summary", ""),
        }

    except Exception as e:
        print(f"[Decision] Critical error: {e}")

        return {
            "emergency_type": "General",
            "severity": "LOW",
            "advice": "System fallback active. Please stay safe.",
            "location": "Unknown"
        }