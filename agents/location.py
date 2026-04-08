"""
📍 Location Agent — Handles geolocation and reverse geocoding

Takes lat/lon from browser, returns formatted location info.
Uses Nominatim (OpenStreetMap) for reverse geocoding — no API key needed.
"""

import httpx

# Default location (Bangalore, India)
DEFAULT_LAT = 12.9716
DEFAULT_LON = 77.5946
DEFAULT_CITY = "Bangalore"


async def get_location(lat: float = None, lon: float = None) -> dict:
    """
    Process location data.
    Returns: { lat, lon, city, region, country, display_name }
    """
    if lat is None or lon is None:
        return {
            "lat": DEFAULT_LAT,
            "lon": DEFAULT_LON,
            "city": DEFAULT_CITY,
            "region": "Karnataka",
            "country": "India",
            "display_name": f"{DEFAULT_CITY}, Karnataka, India",
            "source": "default"
        }

    # Try reverse geocoding with Nominatim
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={
                    "lat": lat,
                    "lon": lon,
                    "format": "json",
                    "zoom": 14,
                    "addressdetails": 1
                },
                headers={"User-Agent": "SmartEmergencyResponseSystem/1.0"}
            )
            data = resp.json()
            address = data.get("address", {})

            city = (
                address.get("city")
                or address.get("town")
                or address.get("village")
                or address.get("suburb")
                or "Unknown"
            )

            return {
                "lat": lat,
                "lon": lon,
                "city": city,
                "region": address.get("state", "Unknown"),
                "country": address.get("country", "Unknown"),
                "display_name": data.get("display_name", f"{lat}, {lon}"),
                "source": "gps"
            }

    except Exception as e:
        print(f"[Location] Reverse geocoding failed ({e}), using coordinates only")
        return {
            "lat": lat,
            "lon": lon,
            "city": "Unknown",
            "region": "Unknown",
            "country": "Unknown",
            "display_name": f"Coordinates: {lat:.4f}, {lon:.4f}",
            "source": "gps_raw"
        }
