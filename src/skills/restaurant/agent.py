"""
Restaurant Recommendation Skill.
Finds and recommends dining options paired with the itinerary.
"""

from __future__ import annotations

from google.adk.agents import Agent

from src.core import get_prompt_loader, skill_model
from src.tools import search_restaurants, check_restaurant_reviews


def create_restaurant_skill() -> Agent:
    """Factory to create the restaurant recommendation skill agent."""
    prompts = get_prompt_loader()

    return Agent(
        name="restaurant_skill",
        model=skill_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get("skills.yaml", "restaurant.instruction"),
        description="Recommends restaurants and food spots paired with itinerary areas.",
        tools=[
            search_restaurants,       # Local tool function
            check_restaurant_reviews, # Local tool function
        ],
    )
