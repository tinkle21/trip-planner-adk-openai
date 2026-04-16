# Trip Planner ADK — Architecture

## System Overview

```
                    ┌──────────────┐
                    │   User       │
                    └──────┬───────┘
                           │
                           ▼
                ┌──────────────────────┐
                │  ADK Runner          │
                │  + Session Service   │
                └──────────┬───────────┘
                           │
                           ▼
            ┌──────────────────────────────┐
            │   trip_planner (Root)        │
            │   gemini-2.0-pro             │
            │   Tools: user_prefs, date    │
            └──┬──────────┬───────────┬────┘
               │          │           │
       ┌───────▼──┐  ┌────▼──────┐  ┌▼────────────┐
       │ booking  │  │experience │  │ budget      │
       │ agent    │  │ agent     │  │ agent       │
       └──┬──────┬┘  └──┬──────┬─┘  └──┬──────────┘
          │      │      │      │        │
    ┌─────▼┐  ┌──▼─┐ ┌─▼──┐ ┌─▼───┐   │
    │flight│  │hotel│ │itin│ │rest │   │
    │skill │  │skill│ │skill│ │skill│   │
    └──┬───┘  └──┬─┘ └──┬─┘ └─────┘   │
       │         │      │              │
       ▼         ▼      ▼              ▼
    ╔═══════════════════════════════════════╗
    ║     MCP Servers (External Tools)      ║
    ║  ┌────────┐ ┌────────┐ ┌──────────┐  ║
    ║  │Flight  │ │Hotel   │ │Weather   │  ║
    ║  │:3001   │ │:3002   │ │:3003     │  ║
    ║  └────────┘ └────────┘ └──────────┘  ║
    ║              ┌──────────┐             ║
    ║              │Currency  │             ║
    ║              │:3004     │             ║
    ║              └──────────┘             ║
    ╚═══════════════════════════════════════╝
```

## Component Breakdown

### Layer 1: Atomic Tools (`src/tools/`)

Plain Python functions, stateless, composable. Used directly by agents.

| Tool | Used By | Purpose |
|------|---------|---------|
| `get_user_preferences` | Root agent | Fetch user profile |
| `get_current_date` | Root agent | Date context |
| `calculate_budget_breakdown` | Budget agent | Financial math |
| `search_attractions` | Itinerary skill | Attraction discovery |
| `get_opening_hours` | Itinerary skill | Timing validation |
| `search_restaurants` | Restaurant skill | Food recommendations |
| `check_restaurant_reviews` | Restaurant skill | Quality validation |

### Layer 2: MCP Servers (`src/mcp_servers/`)

External services exposing tools via Model Context Protocol. Independently deployable, language-agnostic.

| Server | Port | Tools Exposed | Real API |
|--------|------|---------------|----------|
| Flight | 3001 | search_flights, check_seat_availability, get_flight_price_calendar | Amadeus |
| Hotel | 3002 | search_hotels, check_hotel_availability, get_hotel_reviews | Booking.com |
| Weather | 3003 | get_weather_forecast, get_current_weather | OpenWeather |
| Currency | 3004 | convert_currency, get_exchange_rates | Frankfurter |

### Layer 3: Skills (`src/skills/`)

Reusable, focused workflow agents. Each packages instructions + tools for a specific task.

| Skill | Model | Tools |
|-------|-------|-------|
| flight_booking | gemini-2.0-flash | Flight MCP |
| hotel_booking | gemini-2.0-flash | Hotel MCP |
| itinerary | gemini-2.0-flash | attraction tools + Weather MCP |
| restaurant | gemini-2.0-flash | restaurant tools |

### Layer 4: Domain Sub-Agents (`src/agents/`)

Own a business domain. Coordinate between multiple skills with domain-aware reasoning.

| Agent | Domain | Children |
|-------|--------|----------|
| booking_agent | Logistics | flight_booking_skill, hotel_booking_skill |
| experience_agent | On-ground experience | itinerary_skill, restaurant_skill |
| budget_agent | Financial planning | (tools only, no skills) |

### Layer 5: Root Orchestrator (`src/agents/orchestrator/`)

Master coordinator. Receives user input, orchestrates full multi-agent workflow.

## Design Principles

### 1. Clear Responsibility Boundaries

Each layer has a single clear purpose. Tools are hands, skills are trained abilities, sub-agents are team members, the orchestrator is the project manager.

### 2. Model Routing

- Orchestrator uses **gpt-4o** (complex reasoning, coordination)
- Sub-agents and skills use **gpt-4o-mini** (focused, fast execution)
- This saves cost (~10x cheaper) and latency without sacrificing quality.

### 2a. Multi-Provider Support via LiteLLM

All models flow through `src/core/model_factory.py`, which wraps non-Gemini model strings with `LiteLlm`:

```python
# Factory hides provider complexity from agents
def make_model(model_string: str):
    if model_string.startswith("gemini"):
        return model_string  # ADK native
    return LiteLlm(model=model_string)  # LiteLLM routing

# Agents just call the factory
Agent(model=orchestrator_model(), ...)
```

This means swapping providers is a config change:
```bash
# From OpenAI to Claude — just change env
ORCHESTRATOR_MODEL=anthropic/claude-3-5-sonnet-20241022
AGENT_MODEL=anthropic/claude-3-5-haiku-20241022
```

No code changes. The same agent definitions work across OpenAI, Azure, Anthropic, and Gemini.

### 3. Externalized Prompts

All prompts live in `src/prompts/*.yaml`. No instruction strings hardcoded in Python — enables:

- Non-engineers can tune prompts
- A/B testing different prompt variants  
- Version control of prompt changes
- Clean separation of code and content

### 4. Factory Pattern

Every agent is created via a `create_*_agent()` factory function, not as a module-level singleton. Benefits:

- Testability (can create fresh instances per test)
- Configuration injection
- Lazy initialization

### 5. MCP for External Tools

External integrations (flight APIs, hotel APIs) live in MCP servers, not in the agent process. This gives us:

- **Independent deployment**: scale servers separately
- **Language freedom**: write MCP servers in any language
- **Reusability**: the same flight MCP can serve other apps
- **Isolation**: an API failure doesn't crash the agent

### 6. Session as Shared Memory

The ADK session state acts as a shared blackboard. Flight skill writes `flight_cost`, budget agent reads it. No explicit message passing required between agents.

## Execution Flow

```
User: "Plan a 5-day Tokyo trip from Melbourne, $5000, love temples"
 │
 ▼
1. Orchestrator calls get_user_preferences() → {interests: [...], currency: AUD}
2. Orchestrator calls get_current_date() → anchors dates
3. Orchestrator delegates → booking_agent
    3a. booking_agent delegates → flight_booking_skill
        → MCP: search_flights() + check_seat_availability()
        → Returns: Jetstar $650
    3b. booking_agent delegates → hotel_booking_skill
        → MCP: search_hotels() + check_hotel_availability()
        → Returns: Khaosan Tokyo $60/night
    3c. booking_agent synthesises → "Total: $950"
4. Orchestrator delegates → budget_agent
    → Tools: calculate_breakdown() + Currency MCP: convert_currency()
    → Returns: "$810/day remaining = ¥79,785/day"
5. Orchestrator delegates → experience_agent
    5a. experience_agent delegates → itinerary_skill
        → Tools: search_attractions(), get_opening_hours()
        → MCP: get_weather_forecast()
        → Returns: 5-day temple tour plan
    5b. experience_agent delegates → restaurant_skill
        → Tools: search_restaurants(), check_restaurant_reviews()
        → Returns: paired food recommendations
    5c. experience_agent merges → daily plans with meals
6. Orchestrator synthesises everything → Final response to user
```

## A2A Extension Points

Any sub-agent can be exposed as a standalone A2A service:

```bash
# Expose booking agent on its own port
python -m scripts.expose_a2a --agent booking --port 8001
```

Another team's agent can then consume it:

```python
from google.adk.agents import RemoteA2aAgent

booking = RemoteA2aAgent(
    name="booking_agent",
    url="http://trip-planner.internal:8001/a2a/booking_agent",
)
```

This is how this system could integrate with larger enterprise agent ecosystems — the booking agent could be consumed by a corporate travel booking system, loyalty programs, etc.

## Production Considerations

### Observability
- Structured logging via structlog
- OpenTelemetry traces across agent hops
- Session events auditable via session service

### Scaling
- Stateless agent pods (session state externalized to Redis/PostgreSQL)
- MCP servers horizontally scalable
- HPA configured for 2-10 replicas on CPU 70%

### Reliability
- Graceful fallbacks: every MCP has mock data if API fails
- Model fallback: orchestrator falls back to Flash if Pro is throttled
- Circuit breakers on external APIs (recommended addition)

### Security
- Secrets via Kubernetes secrets / Vault
- API key rotation supported via ConfigMap reload
- No PII in logs (user_id only, not names/emails)
- A2A endpoints should sit behind mTLS in production
