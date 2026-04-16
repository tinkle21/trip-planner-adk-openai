"""
Hotel Booking Skill.
A focused, reusable skill for hotel search and recommendation.
Connects to the Hotel MCP server for real data.
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams

from src.config import get_settings
from src.core import get_prompt_loader, skill_model


def create_hotel_booking_skill() -> Agent:
    """Factory to create the hotel booking skill agent."""
    settings = get_settings()
    prompts = get_prompt_loader()

    hotel_mcp = McpToolset(
        connection_params=SseConnectionParams(url=settings.mcp_hotel_url)
    )

    return Agent(
        name="hotel_booking_skill",
        model=skill_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get("skills.yaml", "hotel_booking.instruction"),
        description="Searches hotels, checks availability, and recommends the best options.",
        tools=[hotel_mcp],
    )
