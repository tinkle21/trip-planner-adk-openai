"""
Currency Exchange MCP Server.
Uses the free Frankfurter API for real-time exchange rates.

Run: python -m src.mcp_servers.currency_server.server
"""

from __future__ import annotations

import os

import httpx
from fastmcp import FastMCP

mcp = FastMCP(
    name="currency-exchange",
    description="Real-time currency conversion and exchange rates",
)

CURRENCY_API_URL = os.getenv("CURRENCY_API_URL", "https://api.frankfurter.app")


@mcp.tool()
async def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str,
) -> dict:
    """
    Convert an amount between currencies using live exchange rates.

    Args:
        amount: Amount to convert
        from_currency: Source currency code (e.g., AUD, USD, EUR, JPY)
        to_currency: Target currency code

    Returns:
        Converted amount with exchange rate
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{CURRENCY_API_URL}/latest",
                params={"from": from_currency.upper(), "to": to_currency.upper(), "amount": amount},
                timeout=10.0,
            )
            if resp.status_code == 200:
                data = resp.json()
                converted = data["rates"].get(to_currency.upper(), 0)
                return {
                    "original_amount": amount,
                    "from_currency": from_currency.upper(),
                    "to_currency": to_currency.upper(),
                    "converted_amount": round(converted, 2),
                    "exchange_rate": round(converted / amount, 6) if amount else 0,
                    "date": data.get("date", ""),
                    "source": "frankfurter",
                }
    except Exception:
        pass

    # Fallback rates
    fallback_rates = {
        ("AUD", "JPY"): 98.5,
        ("AUD", "USD"): 0.65,
        ("AUD", "EUR"): 0.60,
        ("AUD", "GBP"): 0.52,
        ("AUD", "THB"): 22.5,
        ("USD", "JPY"): 151.5,
        ("USD", "EUR"): 0.92,
    }
    rate = fallback_rates.get(
        (from_currency.upper(), to_currency.upper()),
        fallback_rates.get((to_currency.upper(), from_currency.upper()), None),
    )
    if rate is None:
        rate = 1.0

    converted = round(amount * rate, 2)
    return {
        "original_amount": amount,
        "from_currency": from_currency.upper(),
        "to_currency": to_currency.upper(),
        "converted_amount": converted,
        "exchange_rate": rate,
        "source": "fallback",
        "warning": "Using cached fallback rates. Live rates unavailable.",
    }


@mcp.tool()
async def get_exchange_rates(base_currency: str = "AUD") -> dict:
    """
    Get current exchange rates for a base currency.

    Args:
        base_currency: Base currency code (default: AUD)

    Returns:
        Exchange rates against major currencies
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{CURRENCY_API_URL}/latest",
                params={"from": base_currency.upper()},
                timeout=10.0,
            )
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "base": base_currency.upper(),
                    "date": data.get("date", ""),
                    "rates": data.get("rates", {}),
                    "source": "frankfurter",
                }
    except Exception:
        pass

    return {
        "base": base_currency.upper(),
        "rates": {"USD": 0.65, "EUR": 0.60, "GBP": 0.52, "JPY": 98.5},
        "source": "fallback",
    }


if __name__ == "__main__":
    import asyncio
    port = int(os.getenv("MCP_CURRENCY_SERVER_PORT", "3004"))
    print(f"[Currency MCP] Starting on port {port}")
    asyncio.run(mcp.run_sse_async(host="0.0.0.0", port=port))
