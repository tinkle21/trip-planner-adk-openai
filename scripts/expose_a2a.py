"""
Expose agents via A2A protocol.
Makes sub-agents available as independent services for cross-team consumption.

Usage:
    # Expose booking agent as A2A service
    python -m scripts.expose_a2a --agent booking --port 8001

    # Expose experience agent
    python -m scripts.expose_a2a --agent experience --port 8002
"""

from __future__ import annotations

import argparse

import uvicorn
from google.adk.a2a import to_a2a

from src.agents.booking.agent import create_booking_agent
from src.agents.experience.agent import create_experience_agent
from src.agents.budget.agent import create_budget_agent


AGENT_FACTORIES = {
    "booking": create_booking_agent,
    "experience": create_experience_agent,
    "budget": create_budget_agent,
}


def main():
    parser = argparse.ArgumentParser(description="Expose ADK agent via A2A protocol")
    parser.add_argument(
        "--agent",
        choices=list(AGENT_FACTORIES.keys()),
        required=True,
        help="Which agent to expose",
    )
    parser.add_argument("--port", type=int, default=8001, help="Port to serve on")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    args = parser.parse_args()

    agent = AGENT_FACTORIES[args.agent]()
    print(f"🌐 Exposing {args.agent}_agent via A2A on http://{args.host}:{args.port}")

    app = to_a2a(agent)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
