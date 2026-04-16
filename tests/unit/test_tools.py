"""
Unit tests for atomic tool functions.
Run: pytest tests/unit/test_tools.py -v
"""

from __future__ import annotations

import pytest

from src.tools import (
    calculate_budget_breakdown,
    check_restaurant_reviews,
    get_current_date,
    get_opening_hours,
    get_user_preferences,
    search_attractions,
    search_restaurants,
)


class TestUserPreferences:
    def test_default_user(self):
        prefs = get_user_preferences("unknown_user")
        assert prefs["home_city"] == "Melbourne"
        assert prefs["home_currency"] == "AUD"
        assert "interests" in prefs

    def test_known_user(self):
        prefs = get_user_preferences("ashish")
        assert prefs["user_id"] == "ashish"
        assert "street food" in prefs["interests"]


class TestCurrentDate:
    def test_returns_iso_date(self):
        result = get_current_date()
        assert "date" in result
        assert "day_of_week" in result
        assert "season_northern_hemisphere" in result
        assert "season_southern_hemisphere" in result

    def test_opposite_seasons(self):
        result = get_current_date()
        # Hemispheres should always have opposite seasons
        opposites = {
            "Summer": "Winter",
            "Winter": "Summer",
            "Spring": "Autumn",
            "Autumn": "Spring",
        }
        north = result["season_northern_hemisphere"]
        south = result["season_southern_hemisphere"]
        assert opposites[north] == south


class TestBudgetBreakdown:
    def test_healthy_budget(self):
        result = calculate_budget_breakdown(
            total_budget=5000,
            flight_cost=650,
            hotel_cost=300,
            trip_days=5,
        )
        assert result["fixed_costs"]["total_fixed"] == 950
        assert result["remaining"]["total_remaining"] == 4050
        assert result["trip_days"] == 5
        assert len(result["warnings"]) == 0

    def test_over_budget(self):
        result = calculate_budget_breakdown(
            total_budget=500,
            flight_cost=600,
            hotel_cost=300,
            trip_days=3,
        )
        assert len(result["warnings"]) > 0
        assert "OVER BUDGET" in result["warnings"][0]

    def test_tight_budget_warning(self):
        result = calculate_budget_breakdown(
            total_budget=1000,
            flight_cost=650,
            hotel_cost=200,
            trip_days=5,
        )
        # 850/1000 = 85% fixed, remaining 15% which is <20%
        assert len(result["warnings"]) > 0

    def test_zero_trip_days(self):
        result = calculate_budget_breakdown(
            total_budget=1000,
            flight_cost=500,
            hotel_cost=200,
            trip_days=0,
        )
        assert result["remaining"]["daily_budget"] == 0


class TestAttractions:
    def test_search_tokyo_temples(self):
        result = search_attractions("Tokyo", "temples")
        assert result["city"] == "Tokyo"
        assert result["results_count"] > 0
        assert any("Senso-ji" in a["name"] for a in result["attractions"])

    def test_unknown_city_returns_empty(self):
        result = search_attractions("Atlantis", "temples")
        assert result["results_count"] == 0

    def test_limit_applied(self):
        result = search_attractions("Tokyo", "general", limit=2)
        assert result["results_count"] <= 2


class TestOpeningHours:
    def test_known_place(self):
        result = get_opening_hours("Senso-ji Temple", "Tokyo")
        assert result["open"] == "06:00"
        assert result["close"] == "17:00"

    def test_unknown_place_returns_default(self):
        result = get_opening_hours("Fictional Place", "Nowhere")
        assert "open" in result
        assert "close" in result


class TestRestaurants:
    def test_search_by_cuisine(self):
        result = search_restaurants("Tokyo", cuisine_type="ramen")
        assert result["results_count"] > 0
        assert all(r["cuisine"] == "ramen" for r in result["restaurants"])

    def test_search_by_area(self):
        result = search_restaurants("Tokyo", area="Shibuya")
        assert any(r["area"] == "Shibuya" for r in result["restaurants"])

    def test_reviews_structure(self):
        result = check_restaurant_reviews("Ichiran Ramen")
        assert "average_rating" in result
        assert "recent_reviews" in result
        assert isinstance(result["recent_reviews"], list)
