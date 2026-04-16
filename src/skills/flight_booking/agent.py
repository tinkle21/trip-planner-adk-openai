"""
Flight Booking Skill.
A focused, reusable skill that handles the flight search-and-recommend workflow.
Connects to the Flight MCP server for real data.
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams

from src.config import get_settings
from src.core import get_prompt_loader, skill_model


def create_flight_booking_skill() -> Agent:
    """Factory to create the flight booking skill agent."""
    settings = get_settings()
    prompts = get_prompt_loader()

    # Connect to Flight MCP server
    flight_mcp = McpToolset(
        connection_params=SseConnectionParams(url=settings.mcp_flight_url)
    )

    return Agent(
        name="flight_booking_skill",
        model=skill_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get("skills.yaml", "flight_booking.instruction"),
        description="Searches flights, checks availability, and recommends the best options.",
        tools=[flight_mcp],
    )
