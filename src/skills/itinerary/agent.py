"""
Itinerary Planning Skill.
Builds day-by-day travel itineraries using attraction search,
opening hours, and weather data.
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams

from src.config import get_settings
from src.core import get_prompt_loader, skill_model
from src.tools import search_attractions, get_opening_hours


def create_itinerary_skill() -> Agent:
    """Factory to create the itinerary planning skill agent."""
    settings = get_settings()
    prompts = get_prompt_loader()

    # Weather MCP for outdoor/indoor planning
    weather_mcp = McpToolset(
        connection_params=SseConnectionParams(url=settings.mcp_weather_url)
    )

    return Agent(
        name="itinerary_skill",
        model=skill_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get("skills.yaml", "itinerary.instruction"),
        description="Creates day-by-day itineraries with attractions and timing.",
        tools=[
            search_attractions,   # Local tool function
            get_opening_hours,    # Local tool function
            weather_mcp,          # MCP server tools
        ],
    )
