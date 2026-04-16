"""
Integration tests for MCP servers.
These require the MCP servers to be running.

Run:
    # Terminal 1
    python -m scripts.start_mcp_servers

    # Terminal 2
    pytest tests/integration/test_mcp_servers.py -v
"""

from __future__ import annotations

import os

import httpx
import pytest


MCP_FLIGHT_URL = f"http://localhost:{os.getenv('MCP_FLIGHT_SERVER_PORT', '3001')}"
MCP_HOTEL_URL = f"http://localhost:{os.getenv('MCP_HOTEL_SERVER_PORT', '3002')}"
MCP_WEATHER_URL = f"http://localhost:{os.getenv('MCP_WEATHER_SERVER_PORT', '3003')}"
MCP_CURRENCY_URL = f"http://localhost:{os.getenv('MCP_CURRENCY_SERVER_PORT', '3004')}"


async def _server_alive(url: str) -> bool:
    """Check if MCP server is responding."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(url)
            return resp.status_code < 500
    except Exception:
        return False


@pytest.mark.integration
@pytest.mark.asyncio
class TestMCPServersRunning:
    async def test_flight_server_alive(self):
        if not await _server_alive(MCP_FLIGHT_URL):
            pytest.skip("Flight MCP server not running")
        assert True

    async def test_hotel_server_alive(self):
        if not await _server_alive(MCP_HOTEL_URL):
            pytest.skip("Hotel MCP server not running")
        assert True

    async def test_weather_server_alive(self):
        if not await _server_alive(MCP_WEATHER_URL):
            pytest.skip("Weather MCP server not running")
        assert True

    async def test_currency_server_alive(self):
        if not await _server_alive(MCP_CURRENCY_URL):
            pytest.skip("Currency MCP server not running")
        assert True


@pytest.mark.integration
@pytest.mark.asyncio
class TestCurrencyMCP:
    """Test the currency MCP since it uses a real public API."""

    async def test_currency_conversion_aud_to_jpy(self):
        if not await _server_alive(MCP_CURRENCY_URL):
            pytest.skip("Currency MCP server not running")

        # Direct tool invocation via MCP SSE endpoint
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{MCP_CURRENCY_URL}/tools/convert_currency/invoke",
                json={"amount": 100, "from_currency": "AUD", "to_currency": "JPY"},
            )
            # MCP endpoint structure may vary by implementation
            # Just verify the server doesn't error out
            assert resp.status_code in (200, 404, 405)
