"""
Atomic Tool Functions.
Simple, stateless functions used directly by agents as tools.
These are NOT MCP servers — they're plain Python functions registered with ADK.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any


# ── User Preferences Tool ────────────────────────────────────

def get_user_preferences(user_id: str) -> dict:
    """
    Retrieve saved user travel preferences.

    Args:
        user_id: Unique user identifier

    Returns:
        User preferences including interests, pace, dietary needs, home city
    """
    # In production: fetch from database / user profile service
    profiles = {
        "default": {
            "user_id": user_id,
            "home_city": "Melbourne",
            "home_airport": "MEL",
            "home_currency": "AUD",
            "interests": ["culture", "food", "history"],
            "travel_pace": "moderate",
            "dietary": "no restrictions",
            "accommodation_preference": "mid-range",
            "budget_sensitivity": "moderate",
        },
        "ashish": {
            "user_id": "ashish",
            "home_city": "Melbourne",
            "home_airport": "MEL",
            "home_currency": "AUD",
            "interests": ["street food", "temples", "technology", "photography"],
            "travel_pace": "relaxed",
            "dietary": "vegetarian-friendly",
            "accommodation_preference": "mid-range",
            "budget_sensitivity": "value-conscious",
        },
    }
    return profiles.get(user_id, profiles["default"])


# ── Date/Time Tool ───────────────────────────────────────────

def get_current_date() -> dict:
    """
    Get the current date and useful travel date context.

    Returns:
        Current date, day of week, and season info
    """
    today = date.today()
    month = today.month

    if month in (12, 1, 2):
        season_north = "Winter"
        season_south = "Summer"
    elif month in (3, 4, 5):
        season_north = "Spring"
        season_south = "Autumn"
    elif month in (6, 7, 8):
        season_north = "Summer"
        season_south = "Winter"
    else:
        season_north = "Autumn"
        season_south = "Spring"

    return {
        "date": today.isoformat(),
        "day_of_week": today.strftime("%A"),
        "season_northern_hemisphere": season_north,
        "season_southern_hemisphere": season_south,
        "note": "Use this to understand seasonality at the destination.",
    }


# ── Budget Calculation Tool ──────────────────────────────────

def calculate_budget_breakdown(
    total_budget: float,
    flight_cost: float,
    hotel_cost: float,
    trip_days: int,
    home_currency: str = "AUD",
) -> dict:
    """
    Calculate detailed trip budget breakdown after fixed costs.

    Args:
        total_budget: Total trip budget in home currency
        flight_cost: Total flight cost
        hotel_cost: Total hotel cost
        trip_days: Number of days
        home_currency: Currency code (default: AUD)

    Returns:
        Detailed budget breakdown with daily allowance and warnings
    """
    fixed_costs = flight_cost + hotel_cost
    remaining = total_budget - fixed_costs
    daily_budget = remaining / trip_days if trip_days > 0 else 0
    buffer_10pct = total_budget * 0.10
    daily_after_buffer = (remaining - buffer_10pct) / trip_days if trip_days > 0 else 0

    breakdown = {
        "total_budget": total_budget,
        "currency": home_currency,
        "fixed_costs": {
            "flights": flight_cost,
            "hotels": hotel_cost,
            "total_fixed": fixed_costs,
            "percentage_of_budget": round((fixed_costs / total_budget) * 100, 1) if total_budget else 0,
        },
        "remaining": {
            "total_remaining": round(remaining, 2),
            "recommended_buffer_10pct": round(buffer_10pct, 2),
            "spendable": round(remaining - buffer_10pct, 2),
            "daily_budget": round(daily_budget, 2),
            "daily_budget_after_buffer": round(daily_after_buffer, 2),
        },
        "trip_days": trip_days,
        "warnings": [],
        "suggestions": [],
    }

    # Budget health checks
    if fixed_costs > total_budget:
        breakdown["warnings"].append(
            f"⚠️ OVER BUDGET: Fixed costs ({home_currency} {fixed_costs}) "
            f"exceed total budget ({home_currency} {total_budget}) "
            f"by {home_currency} {fixed_costs - total_budget:.2f}"
        )
    elif remaining < total_budget * 0.20:
        breakdown["warnings"].append(
            "⚠️ Tight budget: Less than 20% remaining for daily expenses."
        )

    if daily_after_buffer < 50:
        breakdown["suggestions"].append(
            "Consider budget accommodation or cheaper flights to increase daily spending."
        )

    if fixed_costs > total_budget * 0.70:
        breakdown["suggestions"].append(
            "Flights + hotels use over 70% of budget. "
            "Look for package deals or alternative dates."
        )

    return breakdown


# ── Attraction Search Tool (used by itinerary skill) ─────────

def search_attractions(
    city: str,
    category: str = "general",
    limit: int = 5,
) -> dict:
    """
    Search for attractions and points of interest in a city.

    Args:
        city: City name
        category: Category filter (temples, museums, nature, food, shopping, nightlife, general)
        limit: Maximum results (default: 5)

    Returns:
        List of attractions with details
    """
    attractions_db = {
        "Tokyo": {
            "temples": [
                {"name": "Senso-ji Temple", "area": "Asakusa", "duration_hours": 1.5, "cost_aud": 0, "rating": 4.7, "tip": "Visit at dawn to avoid crowds"},
                {"name": "Meiji Shrine", "area": "Harajuku", "duration_hours": 1.5, "cost_aud": 0, "rating": 4.8, "tip": "Walk through the torii gate path"},
                {"name": "Zojo-ji Temple", "area": "Minato", "duration_hours": 1.0, "cost_aud": 0, "rating": 4.3, "tip": "Great view of Tokyo Tower behind the temple"},
                {"name": "Gotoku-ji Temple", "area": "Setagaya", "duration_hours": 1.0, "cost_aud": 0, "rating": 4.5, "tip": "The lucky cat temple — hundreds of maneki-neko"},
            ],
            "museums": [
                {"name": "teamLab Borderless", "area": "Azabudai", "duration_hours": 2.5, "cost_aud": 30, "rating": 4.8, "tip": "Book tickets 2 weeks in advance"},
                {"name": "Edo-Tokyo Museum", "area": "Ryogoku", "duration_hours": 2.0, "cost_aud": 8, "rating": 4.5, "tip": "Free English audio guide available"},
                {"name": "Mori Art Museum", "area": "Roppongi", "duration_hours": 1.5, "cost_aud": 15, "rating": 4.4, "tip": "Includes observation deck access"},
            ],
            "food": [
                {"name": "Tsukiji Outer Market", "area": "Tsukiji", "duration_hours": 2.0, "cost_aud": 0, "rating": 4.6, "tip": "Go before 10am for freshest food"},
                {"name": "Omoide Yokocho", "area": "Shinjuku", "duration_hours": 1.5, "cost_aud": 0, "rating": 4.3, "tip": "Tiny yakitori alleys — arrive hungry"},
                {"name": "Takeshita Street", "area": "Harajuku", "duration_hours": 1.0, "cost_aud": 0, "rating": 4.2, "tip": "Try the giant rainbow cotton candy"},
            ],
            "general": [
                {"name": "Shibuya Crossing", "area": "Shibuya", "duration_hours": 0.5, "cost_aud": 0, "rating": 4.5, "tip": "View from Starbucks above for the best photo"},
                {"name": "Akihabara Electric Town", "area": "Akihabara", "duration_hours": 2.0, "cost_aud": 0, "rating": 4.3, "tip": "Retro game shops on side streets"},
                {"name": "Shinjuku Gyoen Garden", "area": "Shinjuku", "duration_hours": 1.5, "cost_aud": 4, "rating": 4.7, "tip": "Perfect for a quiet afternoon"},
                {"name": "Tokyo Skytree", "area": "Sumida", "duration_hours": 1.5, "cost_aud": 25, "rating": 4.4, "tip": "Go at sunset for best views"},
            ],
        },
    }

    city_attractions = attractions_db.get(city, {})
    results = city_attractions.get(category, city_attractions.get("general", []))
    return {
        "city": city,
        "category": category,
        "results_count": min(len(results), limit),
        "attractions": results[:limit],
    }


def get_opening_hours(place_name: str, city: str = "") -> dict:
    """
    Get opening hours for an attraction.

    Args:
        place_name: Name of the attraction
        city: City (optional, for disambiguation)

    Returns:
        Opening hours, closed days, and best visit times
    """
    hours_db = {
        "Senso-ji Temple": {"open": "06:00", "close": "17:00", "closed_day": "None", "best_time": "Early morning (6-8 AM)"},
        "Meiji Shrine": {"open": "05:00", "close": "18:00", "closed_day": "None", "best_time": "Morning"},
        "teamLab Borderless": {"open": "10:00", "close": "19:00", "closed_day": "Tuesday", "best_time": "Weekday afternoon"},
        "Tsukiji Outer Market": {"open": "05:00", "close": "14:00", "closed_day": "Sunday", "best_time": "7-10 AM"},
        "Shibuya Crossing": {"open": "24h", "close": "24h", "closed_day": "None", "best_time": "Evening rush hour"},
    }

    info = hours_db.get(place_name, {
        "open": "09:00", "close": "17:00", "closed_day": "Unknown", "best_time": "Check locally",
    })

    return {"place": place_name, "city": city, **info}


# ── Restaurant Search Tool ───────────────────────────────────

def search_restaurants(
    city: str,
    cuisine_type: str = "local",
    area: str = "",
    price_level: str = "mid-range",
    limit: int = 5,
) -> dict:
    """
    Search for restaurants and food spots.

    Args:
        city: City name
        cuisine_type: Type of cuisine (local, street_food, ramen, sushi, izakaya, fine_dining)
        area: Neighbourhood to search in (optional)
        price_level: budget, mid-range, fine-dining
        limit: Maximum results (default: 5)

    Returns:
        Restaurant recommendations with details
    """
    restaurants_db = {
        "Tokyo": [
            {"name": "Ichiran Ramen", "area": "Shibuya", "cuisine": "ramen", "price": "$", "rating": 4.5, "must_try": "Original Tonkotsu Ramen", "wait_time": "15-30 min"},
            {"name": "Tsuta Ramen", "area": "Sugamo", "cuisine": "ramen", "price": "$$", "rating": 4.7, "must_try": "Shoyu Soba — Michelin starred", "wait_time": "45-60 min"},
            {"name": "Gonpachi Nishi-Azabu", "area": "Roppongi", "cuisine": "izakaya", "price": "$$$", "rating": 4.4, "must_try": "Soba noodles — Kill Bill restaurant", "wait_time": "30 min with reservation"},
            {"name": "Tsukiji Outer Market Stalls", "area": "Tsukiji", "cuisine": "street_food", "price": "$", "rating": 4.6, "must_try": "Tamagoyaki, fresh sashimi", "wait_time": "Varies by stall"},
            {"name": "Nakiryu", "area": "Otsuka", "cuisine": "ramen", "price": "$$", "rating": 4.8, "must_try": "Tantanmen — Michelin starred ramen", "wait_time": "60-90 min"},
            {"name": "Omoide Yokocho Stalls", "area": "Shinjuku", "cuisine": "street_food", "price": "$", "rating": 4.3, "must_try": "Yakitori skewers", "wait_time": "10 min"},
            {"name": "Sukiyabashi Jiro", "area": "Ginza", "cuisine": "sushi", "price": "$$$$", "rating": 4.9, "must_try": "Omakase — reservation only", "wait_time": "Booking months ahead"},
        ],
    }

    results = restaurants_db.get(city, [])

    if cuisine_type and cuisine_type != "local":
        results = [r for r in results if r["cuisine"] == cuisine_type] or results
    if area:
        area_match = [r for r in results if r["area"].lower() == area.lower()]
        if area_match:
            results = area_match

    return {
        "city": city,
        "cuisine_filter": cuisine_type,
        "area_filter": area,
        "results_count": min(len(results), limit),
        "restaurants": results[:limit],
    }


def check_restaurant_reviews(restaurant_name: str) -> dict:
    """
    Get recent reviews for a restaurant.

    Args:
        restaurant_name: Name of the restaurant

    Returns:
        Rating summary and recent reviews
    """
    return {
        "restaurant": restaurant_name,
        "average_rating": 4.5,
        "total_reviews": 832,
        "highlights": ["Authentic flavours", "Worth the queue", "Great atmosphere"],
        "recent_reviews": [
            {"rating": 5, "text": "Best ramen I've ever had. The broth is incredible."},
            {"rating": 4, "text": "Long wait but worth it. Go early to avoid the rush."},
        ],
    }
