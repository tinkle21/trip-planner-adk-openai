"""
End-to-end test of the trip planner workflow.
Requires: MCP servers running + GOOGLE_API_KEY set.

Run: pytest tests/e2e/test_trip_planning.py -v -m e2e
"""

from __future__ import annotations

import os

import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


@pytest.mark.e2e
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="Requires OPENAI_API_KEY for E2E tests",
)
class TestTripPlannerE2E:
    @pytest.fixture
    def runner(self):
        from src.agents.orchestrator.agent import create_root_agent

        agent = create_root_agent()
        session_service = InMemorySessionService()
        return Runner(
            agent=agent,
            app_name="trip_planner_test",
            session_service=session_service,
        )

    @pytest.fixture
    def session(self, runner):
        return runner.session_service.create_session(
            app_name="trip_planner_test",
            user_id="test_user",
        )

    def test_simple_weather_query(self, runner, session):
        """Minimal test — just ensure the agent responds."""
        response = runner.run(
            user_id="test_user",
            session_id=session.id,
            new_message=types.Content(
                role="user",
                parts=[types.Part(text="What's the weather like in Tokyo this week?")],
            ),
        )

        final_text = None
        for event in response:
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_text = part.text

        assert final_text is not None
        assert len(final_text) > 20

    def test_full_trip_plan(self, runner, session):
        """End-to-end: plan a complete trip."""
        response = runner.run(
            user_id="test_user",
            session_id=session.id,
            new_message=types.Content(
                role="user",
                parts=[types.Part(text=(
                    "Plan me a 3-day trip to Tokyo from Melbourne, "
                    "budget $3000 AUD. I love temples and street food."
                ))],
            ),
        )

        final_text = None
        agent_transfers = []

        for event in response:
            if hasattr(event, "author") and "transfer" in str(getattr(event, "type", "")):
                agent_transfers.append(event.author)
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_text = part.text

        # Verify full plan was generated
        assert final_text is not None
        plan_lower = final_text.lower()
        assert any(word in plan_lower for word in ["flight", "tokyo"])
        assert any(word in plan_lower for word in ["hotel", "accommodation"])
