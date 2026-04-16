"""
Trip Planner ADK — Main Entry Point.

Usage:
    # Interactive CLI mode
    python -m src.main

    # ADK Web UI
    adk web src/agents/orchestrator/

    # With A2A exposed
    adk api_server --a2a --port 8080 src/agents/orchestrator/
"""

from __future__ import annotations

import asyncio

from google.adk.runners import Runner
from google.genai import types

from src.agents.orchestrator.agent import create_root_agent
from src.config import get_settings
from src.core import setup_logging, get_logger, create_session_service


async def run_interactive():
    """Run the trip planner in interactive CLI mode."""
    setup_logging()
    logger = get_logger("main")
    settings = get_settings()

    logger.info(
        "starting_trip_planner",
        app=settings.app_name,
        env=settings.app_env.value,
        orchestrator_model=settings.orchestrator_model,
    )

    # Create agent, session, runner
    root_agent = create_root_agent()
    session_service = create_session_service()
    runner = Runner(
        agent=root_agent,
        app_name=settings.app_name,
        session_service=session_service,
    )

    # Create session
    session = session_service.create_session(
        app_name=settings.app_name,
        user_id="interactive_user",
        state={"source": "cli"},
    )

    print("\n" + "=" * 60)
    print("🌍  Trip Planner ADK — Interactive Mode")
    print("=" * 60)
    print("Type your travel request, or 'quit' to exit.\n")
    print("Example: Plan me a 5-day trip to Tokyo from Melbourne,")
    print("         budget $5000, I love street food and temples.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 Goodbye!")
            break

        if user_input.lower() in ("quit", "exit", "q"):
            print("\n👋 Goodbye! Happy travels!")
            break

        if not user_input:
            continue

        logger.info("user_message", message=user_input[:100])

        # Run agent
        response = runner.run(
            user_id="interactive_user",
            session_id=session.id,
            new_message=types.Content(
                role="user",
                parts=[types.Part(text=user_input)],
            ),
        )

        # Stream events
        print("\n🤖 Trip Planner:\n")
        for event in response:
            # Show agent delegation events
            if hasattr(event, "author") and hasattr(event, "type"):
                if "transfer" in str(getattr(event, "type", "")):
                    print(f"  → Delegating to {event.author}...")

            # Show final response
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            print(part.text)
        print()


def main():
    """Entry point."""
    asyncio.run(run_interactive())


if __name__ == "__main__":
    main()
