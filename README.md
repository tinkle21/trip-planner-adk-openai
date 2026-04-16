# 🌍 Trip Planner ADK — Production-Grade Multi-Agent Travel System

A production-ready AI travel planning system built with **Google Agent Development Kit (ADK)** 
and **OpenAI (via LiteLLM)**, demonstrating **MCP servers**, **A2A protocol**, **skills**, 
**sub-agents**, and **tools** in a real-world multi-agent architecture.

**Supports multiple LLM providers** (OpenAI, Azure OpenAI, Anthropic Claude, Google Gemini)
through a single config change — thanks to LiteLLM integration.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    TripPlannerAgent (Root)                   │
│                    model: openai/gpt-4o (LiteLLM)            │
│                                                             │
│  TOOLS: get_user_preferences, get_current_date              │
│                                                             │
│  SUB-AGENTS (model: openai/gpt-4o-mini):                    │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────────┐│
│  │BookingAgent   │ │ExperienceAgent│ │BudgetAgent          ││
│  │              │ │              │ │                      ││
│  │ SKILLS:      │ │ SKILLS:      │ │ TOOLS:               ││
│  │ ├─flight_skill│ │ ├─itinerary  │ │ ├─calculate_breakdown││
│  │ └─hotel_skill│ │ └─restaurant │ │ └─convert_currency   ││
│  │              │ │              │ │                      ││
│  │ MCP:         │ │ MCP:         │ │ MCP:                 ││
│  │ ├─flights_mcp│ │ ├─weather_mcp│ │ └─currency_mcp       ││
│  │ └─hotels_mcp │ │              │ │                      ││
│  └──────────────┘ └──────────────┘ └──────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/your-org/trip-planner-adk.git
cd trip-planner-adk

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies (includes litellm for OpenAI)
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env: set OPENAI_API_KEY=sk-...

# 5. Start MCP servers
python -m scripts.start_mcp_servers

# 6. Run the agent
python -m src.main

# 7. Or run with ADK Web UI
adk web src/agents/orchestrator/
```

## Switching LLM Providers

Change one env var to swap providers — no code changes needed:

```bash
# OpenAI (default)
OPENAI_API_KEY=sk-...
ORCHESTRATOR_MODEL=openai/gpt-4o
AGENT_MODEL=openai/gpt-4o-mini

# Azure OpenAI
AZURE_API_KEY=...
AZURE_API_BASE=https://your-resource.openai.azure.com/
ORCHESTRATOR_MODEL=azure/gpt-4o-deployment

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-...
ORCHESTRATOR_MODEL=anthropic/claude-3-5-sonnet-20241022
AGENT_MODEL=anthropic/claude-3-5-haiku-20241022

# Google Gemini (native ADK support)
GOOGLE_API_KEY=...
ORCHESTRATOR_MODEL=gemini-2.0-pro
AGENT_MODEL=gemini-2.0-flash
```

The `src/core/model_factory.py` handles the routing automatically:
- Gemini models → passed as string (ADK native)
- Everything else → wrapped with `LiteLlm`

## Project Structure

```
trip-planner-adk/
├── src/
│   ├── agents/                    # Agent definitions
│   │   ├── orchestrator/          # Root orchestrator agent
│   │   ├── booking/               # Booking domain sub-agent
│   │   ├── experience/            # Experience domain sub-agent
│   │   └── budget/                # Budget domain sub-agent
│   ├── skills/                    # Reusable skill agents
│   │   ├── flight_booking/
│   │   ├── hotel_booking/
│   │   ├── itinerary/
│   │   └── restaurant/
│   ├── tools/                     # Atomic tool functions
│   ├── mcp_servers/               # MCP server implementations
│   │   ├── flight_server/
│   │   ├── hotel_server/
│   │   ├── weather_server/
│   │   └── currency_server/
│   ├── core/                      # Core infrastructure
│   │   ├── model_factory.py       # ⭐ LiteLLM model router
│   │   ├── prompt_loader.py
│   │   ├── session_factory.py
│   │   └── logging.py
│   ├── prompts/                   # Externalized prompt templates
│   └── config/                    # Configuration management
├── tests/                         # Test suites
├── scripts/                       # Utility scripts
├── deploy/                        # Deployment configs
├── docs/                          # Documentation
└── .github/workflows/             # CI/CD
```

## Tech Stack

- **Framework**: Google ADK v1.x
- **LLM Router**: LiteLLM (100+ model support)
- **Default Models**: GPT-4o (orchestrator), GPT-4o-mini (sub-agents/skills)
- **Alternative Models**: Azure OpenAI, Anthropic Claude, Google Gemini
- **Protocol**: MCP (tool integration), A2A (inter-agent communication)
- **APIs**: Amadeus (flights), Booking.com (hotels), OpenWeather, Frankfurter (currency)
- **Infra**: Docker, Kubernetes-ready

## License

MIT
