"""
Trip Planner Orchestrator — Root Agent.
Coordinates booking_agent, experience_agent, and budget_agent.
This is the entry point for the entire multi-agent system.
"""

from __future__ import annotations

from google.adk.agents import Agent

from src.config import get_settings
from src.core import get_prompt_loader, orchestrator_model
from src.tools import get_user_preferences, get_current_date
from src.agents.booking.agent import create_booking_agent
from src.agents.experience.agent import create_experience_agent
from src.agents.budget.agent import create_budget_agent


def create_root_agent() -> Agent:
    """
    Factory to create the root orchestrator agent.
    
    Agent Hierarchy:
    ┌─ trip_planner (root) ── GPT-4o via LiteLLM
    │  tools: get_user_preferences, get_current_date
    │
    ├── booking_agent ── GPT-4o-mini via LiteLLM
    │   ├── flight_booking_skill (MCP: flight-search)
    │   └── hotel_booking_skill  (MCP: hotel-search)
    │
    ├── experience_agent ── GPT-4o-mini via LiteLLM
    │   ├── itinerary_skill (tools + MCP: weather)
    │   └── restaurant_skill (tools)
    │
    └── budget_agent ── GPT-4o-mini via LiteLLM
        tools: calculate_budget_breakdown
        MCP: currency-exchange
    """
    prompts = get_prompt_loader()

    booking_agent = create_booking_agent()
    experience_agent = create_experience_agent()
    budget_agent = create_budget_agent()

    return Agent(
        name="trip_planner",
        model=orchestrator_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get_instruction("orchestrator.yaml"),
        description=prompts.get("orchestrator.yaml", "description"),
        tools=[
            get_user_preferences,  # Atomic tool — fetch user profile
            get_current_date,      # Atomic tool — date context
        ],
        sub_agents=[
            booking_agent,
            experience_agent,
            budget_agent,
        ],
    )


# ── ADK entry point ──────────────────────────────────────────
# ADK CLI / Web UI looks for `root_agent` at module level

root_agent = create_root_agent()
