"""
Hotel Search MCP Server.
Provides hotel search tools via Model Context Protocol.

Run: python -m src.mcp_servers.hotel_server.server
"""

from __future__ import annotations

import os

import httpx
from fastmcp import FastMCP

mcp = FastMCP(
    name="hotel-search",
    description="Search and compare hotels and accommodation",
)

HOTEL_API_KEY = os.getenv("HOTEL_API_KEY", "")
HOTEL_API_HOST = os.getenv("HOTEL_API_HOST", "booking-com.p.rapidapi.com")


def _mock_hotels(city: str, nights: int) -> list[dict]:
    """Generate realistic mock hotel data."""
    hotels_db = {
        "Tokyo": [
            {
                "id": "HT001",
                "name": "Shinjuku Granbell Hotel",
                "area": "Shinjuku",
                "price_per_night_aud": 180,
                "total_aud": 180 * nights,
                "rating": 4.5,
                "stars": 4,
                "amenities": ["Free WiFi", "Restaurant", "Bar", "24h Front Desk"],
                "free_cancellation": True,
                "distance_to_centre_km": 1.2,
            },
            {
                "id": "HT002",
                "name": "MUJI Hotel Ginza",
                "area": "Ginza",
                "price_per_night_aud": 250,
                "total_aud": 250 * nights,
                "rating": 4.7,
                "stars": 4,
                "amenities": ["Free WiFi", "Restaurant", "Spa", "Minimalist Design"],
                "free_cancellation": True,
                "distance_to_centre_km": 0.5,
            },
            {
                "id": "HT003",
                "name": "Khaosan Tokyo Kabuki",
                "area": "Asakusa",
                "price_per_night_aud": 55,
                "total_aud": 55 * nights,
                "rating": 4.1,
                "stars": 2,
                "amenities": ["Free WiFi", "Shared Kitchen", "Lounge", "Laundry"],
                "free_cancellation": False,
                "distance_to_centre_km": 3.5,
            },
            {
                "id": "HT004",
                "name": "Park Hyatt Tokyo",
                "area": "Shinjuku",
                "price_per_night_aud": 620,
                "total_aud": 620 * nights,
                "rating": 4.9,
                "stars": 5,
                "amenities": ["Pool", "Spa", "Gym", "Fine Dining", "City Views"],
                "free_cancellation": True,
                "distance_to_centre_km": 0.8,
            },
        ],
        "Melbourne": [
            {
                "id": "HT010",
                "name": "QT Melbourne",
                "area": "CBD",
                "price_per_night_aud": 195,
                "total_aud": 195 * nights,
                "rating": 4.5,
                "stars": 4,
                "amenities": ["Free WiFi", "Restaurant", "Bar", "Rooftop"],
                "free_cancellation": True,
                "distance_to_centre_km": 0.3,
            },
        ],
    }
    return hotels_db.get(city, hotels_db.get("Tokyo", []))


@mcp.tool()
async def search_hotels(
    city: str,
    checkin_date: str,
    nights: int,
    adults: int = 2,
    max_price_per_night: float | None = None,
    min_rating: float | None = None,
) -> dict:
    """
    Search for hotels in a city.
    
    Args:
        city: City name (e.g., Tokyo, Melbourne, Paris)
        checkin_date: Check-in date in YYYY-MM-DD format
        nights: Number of nights
        adults: Number of adult guests (default: 2)
        max_price_per_night: Maximum nightly rate in AUD (optional)
        min_rating: Minimum guest rating 1-5 (optional)
    
    Returns:
        Dictionary with hotel options including price, rating, amenities
    """
    hotels = _mock_hotels(city, nights)
    
    if max_price_per_night:
        hotels = [h for h in hotels if h["price_per_night_aud"] <= max_price_per_night]
    if min_rating:
        hotels = [h for h in hotels if h["rating"] >= min_rating]
    
    return {
        "city": city,
        "checkin": checkin_date,
        "nights": nights,
        "adults": adults,
        "results_count": len(hotels),
        "hotels": hotels,
    }


@mcp.tool()
async def check_hotel_availability(
    hotel_id: str,
    checkin_date: str,
    nights: int,
) -> dict:
    """
    Check room availability for a specific hotel.
    
    Args:
        hotel_id: Hotel identifier from search results
        checkin_date: Check-in date in YYYY-MM-DD format
        nights: Number of nights
    
    Returns:
        Availability status and room types
    """
    return {
        "hotel_id": hotel_id,
        "checkin": checkin_date,
        "nights": nights,
        "available": True,
        "room_types": [
            {"type": "Standard Double", "available": True, "price_modifier": 1.0},
            {"type": "Superior Twin", "available": True, "price_modifier": 1.2},
            {"type": "Suite", "available": False, "price_modifier": 2.0},
        ],
    }


@mcp.tool()
async def get_hotel_reviews(
    hotel_id: str,
    limit: int = 5,
) -> dict:
    """
    Get recent guest reviews for a hotel.
    
    Args:
        hotel_id: Hotel identifier
        limit: Number of reviews to return (default: 5)
    
    Returns:
        Review summary and individual reviews
    """
    return {
        "hotel_id": hotel_id,
        "average_rating": 4.5,
        "total_reviews": 1247,
        "reviews": [
            {"rating": 5, "title": "Perfect location", "text": "Walking distance to everything in Shinjuku."},
            {"rating": 4, "title": "Great value", "text": "Clean, modern, and affordable for Tokyo."},
            {"rating": 5, "title": "Loved it", "text": "Staff were incredibly helpful with restaurant recommendations."},
        ][:limit],
    }


if __name__ == "__main__":
    import asyncio
    port = int(os.getenv("MCP_HOTEL_SERVER_PORT", "3002"))
    print(f"[Hotel MCP] Starting on port {port}")
    asyncio.run(mcp.run_sse_async(host="0.0.0.0", port=port))
