"""
Experience Agent — Domain owner for on-ground experiences.
Coordinates itinerary_skill and restaurant_skill.
"""

from __future__ import annotations

from google.adk.agents import Agent

from src.core import agent_model, get_prompt_loader
from src.skills.itinerary.agent import create_itinerary_skill
from src.skills.restaurant.agent import create_restaurant_skill


def create_experience_agent() -> Agent:
    """Factory to create the experience domain agent."""
    prompts = get_prompt_loader()

    itinerary_skill = create_itinerary_skill()
    restaurant_skill = create_restaurant_skill()

    return Agent(
        name="experience_agent",
        model=agent_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get_instruction("experience_agent.yaml"),
        description="On-ground experience specialist creating itineraries with dining.",
        sub_agents=[itinerary_skill, restaurant_skill],
    )
