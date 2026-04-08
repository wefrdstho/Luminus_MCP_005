"""
🌦️ Weather Agent — Fetches current weather and forecast data

Uses OpenWeatherMap API if key available, otherwise returns simulated data.
"""

import os
import httpx

BASE_URL = "https://api.openweathermap.org/data/2.5"


async def get_weather(lat: float, lon: float) -> dict:
    """
    Fetch current weather and 5-day forecast.
    Returns: { current, forecast, source }
    """
    api_key = os.getenv("OPENWEATHER_API_KEY", "")

    if api_key:
        return await _fetch_real_weather(lat, lon, api_key)
    else:
        return _get_simulated_weather(lat, lon)


async def _fetch_real_weather(lat: float, lon: float, api_key: str) -> dict:
    """Fetch real weather data from OpenWeatherMap."""
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            # Current weather
            current_resp = await client.get(f"{BASE_URL}/weather", params={
                "lat": lat, "lon": lon,
                "appid": api_key, "units": "metric"
            })
            current_data = current_resp.json()

            # 5-day forecast
            forecast_resp = await client.get(f"{BASE_URL}/forecast", params={
                "lat": lat, "lon": lon,
                "appid": api_key, "units": "metric"
            })
            forecast_data = forecast_resp.json()

            current = {
                "temp": current_data["main"]["temp"],
                "feels_like": current_data["main"]["feels_like"],
                "humidity": current_data["main"]["humidity"],
                "pressure": current_data["main"]["pressure"],
                "wind_speed": current_data["wind"]["speed"],
                "description": current_data["weather"][0]["description"],
                "icon": current_data["weather"][0]["icon"],
                "rain_1h": current_data.get("rain", {}).get("1h", 0),
                "clouds": current_data["clouds"]["all"],
            }

            # Extract forecast entries (every 3 hours for 5 days = 40 entries)
            forecast_list = []
            for entry in forecast_data.get("list", [])[:16]:  # Next 48 hours
                forecast_list.append({
                    "dt_txt": entry["dt_txt"],
                    "temp": entry["main"]["temp"],
                    "humidity": entry["main"]["humidity"],
                    "description": entry["weather"][0]["description"],
                    "rain_3h": entry.get("rain", {}).get("3h", 0),
                    "wind_speed": entry["wind"]["speed"],
                    "clouds": entry["clouds"]["all"],
                })

            return {
                "current": current,
                "forecast": forecast_list,
                "source": "openweathermap"
            }

    except Exception as e:
        print(f"[Weather] API call failed ({e}), using simulated data")
        return _get_simulated_weather(lat, lon)


def _get_simulated_weather(lat: float, lon: float) -> dict:
    """Return simulated weather data for demo purposes."""
    current = {
        "temp": 28.5,
        "feels_like": 32.0,
        "humidity": 78,
        "pressure": 1008,
        "wind_speed": 4.2,
        "description": "moderate rain",
        "icon": "10d",
        "rain_1h": 5.2,
        "clouds": 85,
    }

    forecast = []
    import random
    temps = [27, 26, 25, 28, 29, 27, 26, 25, 28, 30, 27, 26, 24, 27, 29, 28]
    for i in range(16):
        rain = round(random.uniform(0, 12), 1) if random.random() > 0.3 else 0
        forecast.append({
            "dt_txt": f"2026-04-{8 + i // 8:02d} {(i % 8) * 3:02d}:00:00",
            "temp": temps[i] + round(random.uniform(-2, 2), 1),
            "humidity": random.randint(60, 95),
            "description": random.choice(["light rain", "moderate rain", "heavy rain", "overcast clouds", "scattered clouds"]),
            "rain_3h": rain,
            "wind_speed": round(random.uniform(1, 8), 1),
            "clouds": random.randint(40, 100),
        })

    return {
        "current": current,
        "forecast": forecast,
        "source": "simulated"
    }
