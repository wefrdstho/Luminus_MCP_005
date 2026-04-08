"""
🔍 Analyzer Agent — AI-based Emergency Classification

Uses OpenAI API if available, otherwise falls back to
keyword-based classification.
"""

import os
import json
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Emergency categories
CATEGORIES = [
    "Flood", "Earthquake", "Fire", "Accident",
    "Storm", "Medical", "Landslide", "Drought",
    "Travel Query", "General"
]

# Keyword map for fallback classification
KEYWORD_MAP = {
    "Flood": ["flood", "water level", "submerged", "waterlogged", "inundation", "drowning", "rising water", "dam", "overflow"],
    "Earthquake": ["earthquake", "quake", "tremor", "seismic", "richter", "shaking", "collapse", "aftershock"],
    "Fire": ["fire", "burn", "blaze", "smoke", "flame", "wildfire", "arson", "inferno"],
    "Accident": ["accident", "crash", "collision", "hit", "injured", "road", "vehicle", "car", "truck", "bike"],
    "Storm": ["storm", "cyclone", "hurricane", "tornado", "wind", "typhoon", "thunder", "lightning", "hail"],
    "Medical": ["medical", "hospital", "ambulance", "heart attack", "bleeding", "unconscious", "breath", "poison", "snake", "bite", "fever", "sick"],
    "Landslide": ["landslide", "mudslide", "slope", "hill", "debris", "erosion"],
    "Drought": ["drought", "dry", "water shortage", "famine", "crop failure", "heatwave", "heat wave"],
    "Travel Query": ["travel", "trip", "journey", "should i go", "safe to travel", "commute", "route", "road condition"],
}


async def analyze(text: str) -> dict:
    """
    Analyze user input and classify the emergency type.
    """
    openai_key = os.getenv("OPENAI_API_KEY", "")

    if openai_key:
        return await _analyze_with_openai(text)
    else:
        return _analyze_with_keywords(text)


async def _analyze_with_openai(text: str) -> dict:
    """Use OpenAI for smart classification."""
    try:
        prompt = f"""You are an emergency classification AI. Analyze this user input and classify it.

User Input: "{text}"

Respond ONLY in JSON (no markdown, no code block):

{{
    "type": "<one of: {', '.join(CATEGORIES)}>",
    "confidence": <0.0 to 1.0>,
    "keywords": ["<detected keywords>"],
    "is_emergency": <true or false>,
    "summary": "<one line summary>"
}}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = response.choices[0].message.content.strip()

        result = json.loads(response_text)
        result["source"] = "openai"
        return result

    except Exception as e:
        print(f"[Analyzer] OpenAI failed ({e}), falling back to keywords")
        return _analyze_with_keywords(text)


def _analyze_with_keywords(text: str) -> dict:
    """Fallback: keyword-based classification."""
    text_lower = text.lower()
    scores = {}
    matched_keywords = {}

    for category, keywords in KEYWORD_MAP.items():
        matches = [kw for kw in keywords if kw in text_lower]
        if matches:
            scores[category] = len(matches)
            matched_keywords[category] = matches

    if not scores:
        return {
            "type": "General",
            "confidence": 0.3,
            "keywords": [],
            "is_emergency": False,
            "summary": f"General query: {text[:100]}",
            "source": "keyword_fallback"
        }

    best_category = max(scores, key=scores.get)
    confidence = min(0.5 + (scores[best_category] * 0.15), 0.95)
    is_emergency = best_category not in ["Travel Query", "General"]

    return {
        "type": best_category,
        "confidence": round(confidence, 2),
        "keywords": matched_keywords.get(best_category, []),
        "is_emergency": is_emergency,
        "summary": f"Detected {best_category.lower()} situation based on keywords: {', '.join(matched_keywords.get(best_category, []))}",
        "source": "keyword_fallback"
    }