"""Open-Meteo daily forecast (no API key)."""

from __future__ import annotations

from datetime import date

from app.core.cache import cache_get, cache_set
from app.core.config import settings
from app.core.errors import ExternalServiceError
from app.integrations.http import http_client

# WMO weather codes → short English summary (UI maps these to icons).
WMO_SUMMARY = {
    0: "Clear",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Showers",
    81: "Showers",
    82: "Violent showers",
    85: "Snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm, hail",
    99: "Thunderstorm, heavy hail",
}


async def daily_forecast(lat: float, lng: float, start: date, days: int) -> list[dict]:
    key = f"wx:{lat:.2f}:{lng:.2f}:{start.isoformat()}:{days}"
    if (cached := await cache_get(key)) is not None:
        return cached
    params = {
        "latitude": lat,
        "longitude": lng,
        "timezone": settings.timezone,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,sunrise,sunset",
        "start_date": start.isoformat(),
        "end_date": date.fromordinal(start.toordinal() + days - 1).isoformat(),
    }
    try:
        r = await http_client().get(settings.open_meteo_url, params=params)
        r.raise_for_status()
        d = r.json()["daily"]
    except Exception as e:
        raise ExternalServiceError("Weather service unavailable", code="weather_unavailable") from e
    out = [
        {
            "date": d["time"][i],
            "code": d["weather_code"][i],
            "summary": WMO_SUMMARY.get(d["weather_code"][i], "—"),
            "t_max": d["temperature_2m_max"][i],
            "t_min": d["temperature_2m_min"][i],
            "precip_mm": d["precipitation_sum"][i],
            "sunrise": d["sunrise"][i],
            "sunset": d["sunset"][i],
        }
        for i in range(len(d["time"]))
    ]
    await cache_set(key, out, settings.weather_cache_ttl_s)
    return out
