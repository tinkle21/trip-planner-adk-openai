"""
Budget Agent — Domain owner for financial planning.
Uses tools directly (no skills needed — simple domain).
Connects to Currency MCP server for live exchange rates.
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams

from src.config import get_settings
from src.core import agent_model, get_prompt_loader
from src.tools import calculate_budget_breakdown


def create_budget_agent() -> Agent:
    """Factory to create the budget domain agent."""
    settings = get_settings()
    prompts = get_prompt_loader()

    # Currency MCP for live exchange rates
    currency_mcp = McpToolset(
        connection_params=SseConnectionParams(url=settings.mcp_currency_url)
    )

    return Agent(
        name="budget_agent",
        model=agent_model(),  # LiteLlm-wrapped OpenAI model
        instruction=prompts.get_instruction("budget_agent.yaml"),
        description="Financial analyst tracking and optimising travel budgets.",
        tools=[
            calculate_budget_breakdown,  # Local tool function
            currency_mcp,                # MCP server tools
        ],
    )
