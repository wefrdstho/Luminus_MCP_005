from agents.bert_intent import predict_intent
from agents.predictor import predict_risk
from agents.weather import get_weather
from agents.location import get_location
from agents.trend import analyze_trends as get_trends
from agents.decision import make_decision


async def run_pipeline(user_input, lat=None, lon=None, is_sos=False):

    # 🧠 BERT INTENT
    intent, confidence = predict_intent(user_input)

    print(f"[BERT] Intent: {intent}, Confidence: {confidence}")
    print(f"[Router] Detected Intent: {intent}")

    # 🧠 BASE ANALYSIS
    analysis = {
        "type": intent,
        "summary": user_input
    }

    # 📍 LOCATION
    location = await get_location(lat, lon)

    # ⚙️ DEFAULTS
    weather = {}
    trends = {}
    prediction = {}
    impact = {"severity": "LOW", "score": 10, "color": "#4caf50"}

    # 🚨 CRIME / MEDICAL → FAST RESPONSE
    if intent in ["Theft", "Accident", "Medical"]:
        impact = {
            "severity": "CRITICAL",
            "score": 90,
            "color": "#ff0000"
        }

    # 🌧️ DISASTER → FULL PIPELINE
    elif intent == "Flood":
        weather = await get_weather(location["lat"], location["lon"])
        trends = get_trends(weather)
        prediction = predict_risk(weather, trends)

        impact = {
            "severity": prediction.get("risk_level", "HIGH"),
            "score": 75,
            "color": "#ff9800"
        }

    # 🌍 TRAVEL → WEATHER ONLY
    elif intent == "Travel":
        weather = await get_weather(location["lat"], location["lon"])

        impact = {
            "severity": "LOW",
            "score": 20,
            "color": "#2196f3"
        }

    # ⚪ GENERAL
    else:
        impact = {
            "severity": "LOW",
            "score": 10,
            "color": "#4caf50"
        }

    # 🧠 STATE LOGIC
    state = "SAFE"

    if impact["severity"] in ["HIGH", "CRITICAL"]:
        state = "ONGOING"
    elif prediction and prediction.get("risk_level") == "HIGH":
        state = "PREDICTED"

    # 🧠 FINAL DECISION
    decision = make_decision(
        analysis=analysis,
        location=location,
        weather=weather,
        trends=trends,
        impact=impact,
        is_sos=is_sos,
        prediction=prediction,
        state=state
    )

    # 🔥 ADD CONFIDENCE
    decision["confidence"] = round(confidence, 2)

    return decision


async def process_request(user_input, lat=None, lon=None):
    """Wrapper for normal text queries."""
    return await run_pipeline(user_input, lat, lon, is_sos=False)


async def process_sos(lat=None, lon=None):
    """Wrapper for SOS button."""
    return await run_pipeline("EMERGENCY SOS", lat, lon, is_sos=True)