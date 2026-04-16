# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
cp .env.example .env             # Set at minimum: OPENAI_API_KEY
```

## Running

```bash
# Interactive CLI
python -m src.main

# ADK Web UI (opens browser)
adk web src/agents/orchestrator/

# Expose agent via A2A
adk api_server --a2a --port 8080 src/agents/orchestrator/

# Start MCP servers (required for flight/hotel/weather/currency tools)
python -m scripts.start_mcp_servers
```

## Tests & Linting

```bash
# Unit tests only (default — no API keys or running services required)
pytest tests/unit/ -v

# Integration tests (requires MCP servers running)
pytest tests/integration/ -m integration

# E2E tests (requires API keys + running services)
pytest tests/e2e/ -m e2e

# Single test file
pytest tests/unit/test_tools.py -v

# Lint and format
ruff check src/ tests/
ruff format src/ tests/

# Type checking
mypy src/ --ignore-missing-imports
```

## Architecture

This is a 5-layer multi-agent system built on Google ADK with LiteLLM for multi-provider model support.

```
User → ADK Runner → Orchestrator (gpt-4o)
                      ├── BookingAgent (gpt-4o-mini)
                      │     ├── flight_booking skill → Flight MCP :3001
                      │     └── hotel_booking skill  → Hotel MCP  :3002
                      ├── ExperienceAgent (gpt-4o-mini)
                      │     ├── itinerary skill      → Weather MCP :3003
                      │     └── restaurant skill
                      └── BudgetAgent (gpt-4o-mini)
                            └── tools + Currency MCP :3004
```

**Layer responsibilities:**
- `src/tools/` — Atomic, stateless Python functions (no ADK dependency)
- `src/mcp_servers/` — Independently deployable MCP servers wrapping external APIs (Amadeus, Booking.com, OpenWeather, Frankfurter)
- `src/skills/` — Reusable focused workflow agents (each packages instructions + tools for one task)
- `src/agents/` — Domain sub-agents that coordinate skills; `orchestrator/` is the root
- `src/core/` — Infrastructure: model factory, prompt loader, session factory, logging

**Key design patterns:**
- `src/core/model_factory.py` — Central model routing: Gemini strings pass through as-is; everything else wraps in `LiteLlm`. Agents call `orchestrator_model()` / `agent_model()` / `skill_model()` — never instantiate models directly.
- `src/prompts/*.yaml` — All agent instructions are externalized YAML, loaded at runtime via `src/core/prompt_loader.py`. No instruction strings hardcoded in Python.
- Every agent is created via a `create_*_agent()` factory function for testability and config injection.
- ADK session state is the shared blackboard between agents (e.g. flight skill writes `flight_cost`, budget agent reads it).

## Switching LLM Providers

Change env vars only — no code changes:

```bash
ORCHESTRATOR_MODEL=anthropic/claude-3-5-sonnet-20241022
AGENT_MODEL=anthropic/claude-3-5-haiku-20241022
ANTHROPIC_API_KEY=sk-ant-...
```

Supported prefixes: `openai/`, `azure/`, `anthropic/`, `gemini-` (no prefix).

## MCP Servers

Each server runs on a fixed port and wraps one external API:

| Server | Port | Env vars needed |
|--------|------|----------------|
| Flight | 3001 | `AMADEUS_API_KEY`, `AMADEUS_API_SECRET` |
| Hotel | 3002 | `HOTEL_API_KEY` |
| Weather | 3003 | `OPENWEATHER_API_KEY` |
| Currency | 3004 | none (Frankfurter is free) |

All servers include mock fallbacks when the real API is unavailable.
