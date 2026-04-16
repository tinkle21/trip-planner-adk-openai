"""
Booking Agent — Domain owner for travel logistics.
Coordinates flight_booking_skill and hotel_booking_skill.
"""

from __future__ import annotations

from google.adk.agents import Agent

from src.core import agent_model, get_prompt_loader
from src.skills.flight_booking.agent import create_flight_booking_skill
from src.skills.hotel_booking.agent import create_hotel_booking_skill


def create_booking_agent() -> Agent:
    """Factory to create the booking domain agent."""
    prompts = get_prompt_loader()

    flight_skill = create_flight_booking_skill()
    hotel_skill = create_hotel_booking_skill()

    return Agent(
        name="booking_agent",
        model=agent_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get_instruction("booking_agent.yaml"),
        description="Travel logistics specialist coordinating flights and hotels.",
        sub_agents=[flight_skill, hotel_skill],
    )
