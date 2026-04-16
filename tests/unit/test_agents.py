"""
Unit tests for agent composition and factory functions.
These verify agent structure without calling the LLM.

Run: pytest tests/unit/test_agents.py -v
"""

from __future__ import annotations

import os

import pytest


# Set a dummy API key so LiteLlm doesn't complain during agent construction
os.environ.setdefault("OPENAI_API_KEY", "sk-test-dummy-key")


class TestAgentComposition:
    """Verify agent tree structure matches the designed architecture."""

    def test_root_agent_has_correct_structure(self):
        from src.agents.orchestrator.agent import create_root_agent

        root = create_root_agent()

        assert root.name == "trip_planner"

        # Root should have 3 sub-agents
        sub_agent_names = [a.name for a in root.sub_agents]
        assert "booking_agent" in sub_agent_names
        assert "experience_agent" in sub_agent_names
        assert "budget_agent" in sub_agent_names

    def test_booking_agent_has_skills(self):
        from src.agents.booking.agent import create_booking_agent

        booking = create_booking_agent()
        assert booking.name == "booking_agent"

        skill_names = [a.name for a in booking.sub_agents]
        assert "flight_booking_skill" in skill_names
        assert "hotel_booking_skill" in skill_names

    def test_experience_agent_has_skills(self):
        from src.agents.experience.agent import create_experience_agent

        experience = create_experience_agent()
        assert experience.name == "experience_agent"

        skill_names = [a.name for a in experience.sub_agents]
        assert "itinerary_skill" in skill_names
        assert "restaurant_skill" in skill_names

    def test_budget_agent_uses_tools_not_skills(self):
        from src.agents.budget.agent import create_budget_agent

        budget = create_budget_agent()
        assert budget.name == "budget_agent"

        # Budget agent should NOT have sub-agents (uses tools directly)
        assert not budget.sub_agents or len(budget.sub_agents) == 0
        assert len(budget.tools) > 0


class TestAgentInstructions:
    """Verify agents have proper instructions from prompt files."""

    def test_root_instruction_loaded(self):
        from src.agents.orchestrator.agent import create_root_agent

        root = create_root_agent()
        assert root.instruction is not None
        assert len(root.instruction) > 100  # Real instruction, not empty

    def test_all_agents_have_descriptions(self):
        from src.agents.orchestrator.agent import create_root_agent

        root = create_root_agent()

        def check_recursive(agent, depth=0):
            assert agent.description is not None, f"{agent.name} missing description"
            assert len(agent.description) > 10
            for sub in (agent.sub_agents or []):
                check_recursive(sub, depth + 1)

        check_recursive(root)


class TestModelFactory:
    """Verify the model factory correctly routes to LiteLLM vs native Gemini."""

    def test_openai_model_wrapped_with_litellm(self):
        from google.adk.models.lite_llm import LiteLlm
        from src.core.model_factory import make_model

        model = make_model("openai/gpt-4o")
        assert isinstance(model, LiteLlm)

    def test_anthropic_model_wrapped_with_litellm(self):
        from google.adk.models.lite_llm import LiteLlm
        from src.core.model_factory import make_model

        model = make_model("anthropic/claude-3-5-sonnet-20241022")
        assert isinstance(model, LiteLlm)

    def test_azure_model_wrapped_with_litellm(self):
        from google.adk.models.lite_llm import LiteLlm
        from src.core.model_factory import make_model

        model = make_model("azure/my-gpt4-deployment")
        assert isinstance(model, LiteLlm)

    def test_gemini_model_passes_through_as_string(self):
        from src.core.model_factory import make_model

        model = make_model("gemini-2.0-pro")
        assert isinstance(model, str)
        assert model == "gemini-2.0-pro"
