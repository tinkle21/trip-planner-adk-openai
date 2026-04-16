# Getting Started

## Prerequisites

- Python 3.12+
- Docker (optional, for containerized deployment)
- **OpenAI API key** — https://platform.openai.com/api-keys (default)
- Optional: Azure OpenAI, Anthropic, or Google Gemini keys
- Optional: Amadeus API, OpenWeather API keys for real data

## Local Development Setup

### 1. Clone and install

```bash
git clone <your-repo>/trip-planner-adk.git
cd trip-planner-adk

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` — at minimum set:
```bash
OPENAI_API_KEY=sk-your_key_here
```

Everything else has sensible defaults; external API keys are optional (mock data will be used).

### 3. Start MCP servers

In one terminal:
```bash
python -m scripts.start_mcp_servers
```

This starts:
- Flight MCP on :3001
- Hotel MCP on :3002
- Weather MCP on :3003
- Currency MCP on :3004

### 4. Run the agent

In another terminal:

**Option A: Interactive CLI**
```bash
python -m src.main
```

**Option B: ADK Web UI**
```bash
adk web src/agents/orchestrator/
```
Open http://localhost:8000

**Option C: Expose as A2A service**
```bash
adk api_server --a2a --port 8080 src/agents/orchestrator/
```

## Switching Models & Providers

### Use a different OpenAI model

```bash
# In .env
ORCHESTRATOR_MODEL=openai/gpt-4-turbo
AGENT_MODEL=openai/gpt-3.5-turbo
```

### Switch to Azure OpenAI

```bash
# In .env
AZURE_API_KEY=your_azure_key
AZURE_API_BASE=https://your-resource.openai.azure.com/
AZURE_API_VERSION=2024-02-15-preview
ORCHESTRATOR_MODEL=azure/your-gpt4-deployment
AGENT_MODEL=azure/your-gpt35-deployment
```

### Switch to Anthropic Claude

```bash
# In .env
ANTHROPIC_API_KEY=sk-ant-your_key
ORCHESTRATOR_MODEL=anthropic/claude-3-5-sonnet-20241022
AGENT_MODEL=anthropic/claude-3-5-haiku-20241022
```

### Switch back to Google Gemini

```bash
# In .env
GOOGLE_API_KEY=your_google_key
ORCHESTRATOR_MODEL=gemini-2.0-pro
AGENT_MODEL=gemini-2.0-flash
```

### Mix providers across agents

```bash
# Use Claude for reasoning, GPT-4o-mini for execution
ORCHESTRATOR_MODEL=anthropic/claude-3-5-sonnet-20241022
AGENT_MODEL=openai/gpt-4o-mini
SKILL_MODEL=openai/gpt-4o-mini
```

This is all possible because `src/core/model_factory.py` routes all model strings through LiteLLM (except Gemini which ADK supports natively).

## Docker Setup

```bash
# Set env vars
export OPENAI_API_KEY=sk-your_key

# Start everything
docker compose -f deploy/docker/docker-compose.yml up
```

## Try It Out

Example queries to test with:

```
Plan me a 5-day trip to Tokyo from Melbourne, budget $5000 AUD.
I love street food and temples.
```

```
What's the weather in Paris next week?
```

```
Find me a cheap flight from Sydney to Singapore for next month.
```

```
I have $2000 for a weekend trip. Where should I go?
```

## Running Tests

```bash
# Unit tests (fast, no dependencies)
pytest tests/unit/ -v

# Integration tests (requires MCP servers running)
pytest tests/integration/ -v

# End-to-end tests (requires OPENAI_API_KEY + servers)
pytest tests/e2e/ -v -m e2e
```

## Project Structure Quick Reference

```
src/
├── agents/          # Domain sub-agents (booking, experience, budget)
│   └── orchestrator/# Root agent — ENTRY POINT
├── skills/          # Reusable workflow agents
├── tools/           # Atomic functions
├── mcp_servers/     # MCP server implementations
├── prompts/         # YAML prompt templates
├── core/            
│   ├── model_factory.py    # ⭐ LiteLLM model router
│   ├── prompt_loader.py
│   ├── session_factory.py
│   └── logging.py
├── config/          # Settings
└── main.py          # CLI entry point
```

## Common Tasks

### Add a new skill

1. Create `src/skills/your_skill/agent.py`
2. Add instruction to `src/prompts/skills.yaml`
3. Create a factory function `create_your_skill()` that uses `skill_model()` from `src.core`
4. Plug it into a sub-agent's `sub_agents` list
5. Add unit test in `tests/unit/test_agents.py`

### Add a new MCP server

1. Create `src/mcp_servers/your_server/server.py`
2. Define tools with `@mcp.tool()` decorators
3. Add port to `.env.example` and `src/config/settings.py`
4. Add to `scripts/start_mcp_servers.py`
5. Wire into the relevant skill/agent with `McpToolset`

### Change an agent's behaviour

Edit the YAML file in `src/prompts/` — no code changes needed. Restart the agent.

### Switch models

Change in `.env`:
```bash
ORCHESTRATOR_MODEL=openai/gpt-4o
AGENT_MODEL=openai/gpt-4o-mini
SKILL_MODEL=openai/gpt-4o-mini
```

## Troubleshooting

**"OPENAI_API_KEY not set" error**
- Ensure `.env` has `OPENAI_API_KEY=sk-...`
- Verify `.env` is in the project root (where you run `python -m src.main`)
- Restart your terminal session after editing `.env`

**MCP servers won't start**
- Check ports 3001-3004 aren't in use: `lsof -i :3001`
- Check Python path: `PYTHONPATH=. python -m src.mcp_servers...`

**Agent returns empty responses**
- Verify the API key for your provider is set and valid
- Check MCP servers are running (log shows connection attempts)
- Try a simpler model first (`openai/gpt-4o-mini` for orchestrator)

**Tool not being called**
- Check the agent's instruction mentions the tool by name
- Verify the tool's docstring is descriptive (the LLM reads this)
- Enable DEBUG logging to see tool discovery

**LiteLLM errors with model not found**
- Double-check the model string format: `openai/gpt-4o`, not just `gpt-4o`
- Verify you have the right API key set for that provider
- Consult LiteLLM docs: https://docs.litellm.ai/docs/providers
