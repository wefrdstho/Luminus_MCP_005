def get_intent(user_input: str) -> str:
    text = user_input.lower()

    if any(word in text for word in ["theft", "stolen", "robbery"]):
        return "CRIME"
    elif any(word in text for word in ["accident", "injured", "crash"]):
        return "MEDICAL"
    elif any(word in text for word in ["travel", "trip", "plan"]):
        return "TRAVEL"
    elif any(word in text for word in ["rain", "flood", "storm"]):
        return "DISASTER"
    else:
        return "GENERAL"