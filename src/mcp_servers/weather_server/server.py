"""
Weather Forecast MCP Server.
Provides weather tools via Model Context Protocol.

In production, replace with OpenWeather API integration.
Run: python -m src.mcp_servers.weather_server.server
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import httpx
from fastmcp import FastMCP

mcp = FastMCP(
    name="weather-forecast",
    description="Weather forecasts and conditions for travel planning",
)

OPENWEATHER_KEY = os.getenv("OPENWEATHER_API_KEY", "")
OPENWEATHER_BASE = "https://api.openweathermap.org/data/2.5"


def _mock_forecast(city: str, days: int) -> list[dict]:
    """Generate realistic mock weather data."""
    weather_profiles = {
        "Tokyo": {"base_temp": 24, "condition": "Partly Cloudy", "humidity": 65},
        "Melbourne": {"base_temp": 18, "condition": "Variable", "humidity": 55},
        "Paris": {"base_temp": 20, "condition": "Mostly Sunny", "humidity": 50},
        "London": {"base_temp": 16, "condition": "Overcast", "humidity": 75},
        "Sydney": {"base_temp": 22, "condition": "Sunny", "humidity": 60},
        "New York": {"base_temp": 22, "condition": "Clear", "humidity": 45},
    }
    profile = weather_profiles.get(city, {"base_temp": 22, "condition": "Fair", "humidity": 55})

    conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Clear"]
    forecast = []
    for i in range(days):
        day = datetime.now() + timedelta(days=i)
        temp_var = (hash(f"{city}{i}") % 8) - 4
        forecast.append({
            "date": day.strftime("%Y-%m-%d"),
            "day_of_week": day.strftime("%A"),
            "temp_high_c": profile["base_temp"] + temp_var + 3,
            "temp_low_c": profile["base_temp"] + temp_var - 5,
            "condition": conditions[hash(f"{city}{i}") % len(conditions)],
            "humidity_pct": profile["humidity"] + (hash(f"{city}{i}") % 20) - 10,
            "rain_probability_pct": max(0, min(100, (hash(f"rain{city}{i}") % 60))),
            "wind_kmh": 10 + (hash(f"wind{city}{i}") % 20),
            "uv_index": max(1, min(11, 5 + (hash(f"uv{city}{i}") % 6) - 3)),
            "sunrise": "06:15",
            "sunset": "18:45",
        })
    return forecast


@mcp.tool()
async def get_weather_forecast(
    city: str,
    days: int = 5,
) -> dict:
    """
    Get weather forecast for a city.

    Args:
        city: City name (e.g., Tokyo, Melbourne, Paris)
        days: Number of forecast days (1-14, default: 5)

    Returns:
        Daily weather forecasts including temperature, conditions, rain probability
    """
    days = min(max(1, days), 14)

    # Try OpenWeather API
    if OPENWEATHER_KEY:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{OPENWEATHER_BASE}/forecast/daily",
                params={
                    "q": city,
                    "cnt": days,
                    "appid": OPENWEATHER_KEY,
                    "units": "metric",
                },
            )
            if resp.status_code == 200:
                return resp.json()

    forecast = _mock_forecast(city, days)

    # Compute travel advisory
    rainy_days = sum(1 for d in forecast if d["rain_probability_pct"] > 50)
    hot_days = sum(1 for d in forecast if d["temp_high_c"] > 32)

    advisory = "Great weather for sightseeing!"
    if rainy_days > days // 2:
        advisory = "Pack an umbrella — rain is likely on most days."
    elif hot_days > days // 2:
        advisory = "Very warm — stay hydrated and plan indoor activities for midday."

    return {
        "city": city,
        "source": "mock" if not OPENWEATHER_KEY else "openweather",
        "forecast_days": days,
        "travel_advisory": advisory,
        "daily_forecast": forecast,
    }


@mcp.tool()
async def get_current_weather(city: str) -> dict:
    """
    Get current weather conditions for a city.

    Args:
        city: City name

    Returns:
        Current temperature, conditions, humidity, wind
    """
    if OPENWEATHER_KEY:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{OPENWEATHER_BASE}/weather",
                params={"q": city, "appid": OPENWEATHER_KEY, "units": "metric"},
            )
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "city": city,
                    "temp_c": data["main"]["temp"],
                    "feels_like_c": data["main"]["feels_like"],
                    "condition": data["weather"][0]["description"],
                    "humidity_pct": data["main"]["humidity"],
                    "wind_kmh": round(data["wind"]["speed"] * 3.6, 1),
                }

    return {
        "city": city,
        "temp_c": 23,
        "feels_like_c": 25,
        "condition": "Partly Cloudy",
        "humidity_pct": 62,
        "wind_kmh": 15.2,
        "source": "mock",
    }


if __name__ == "__main__":
    import asyncio
    port = int(os.getenv("MCP_WEATHER_SERVER_PORT", "3003"))
    print(f"[Weather MCP] Starting on port {port}")
    asyncio.run(mcp.run_sse_async(host="0.0.0.0", port=port))
