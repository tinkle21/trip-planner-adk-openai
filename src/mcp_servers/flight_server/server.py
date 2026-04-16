"""
Flight Search MCP Server — Duffel API.
Provides flight search tools via Model Context Protocol.

Uses Duffel API (https://duffel.com) which has a free sandbox mode.
Get your token at https://app.duffel.com → Developers → Access tokens.

Run: python -m src.mcp_servers.flight_server.server
"""

from __future__ import annotations

import os

import httpx
from fastmcp import FastMCP

mcp = FastMCP(
    name="flight-search",
    description="Search and compare flights via Duffel API",
)

# ── Duffel API configuration ─────────────────────────────────

DUFFEL_TOKEN = os.getenv("DUFFEL_ACCESS_TOKEN", "")
DUFFEL_BASE = "https://api.duffel.com"
DUFFEL_VERSION = "v2"


def _duffel_headers() -> dict[str, str]:
    """Build Duffel API headers."""
    return {
        "Authorization": f"Bearer {DUFFEL_TOKEN}",
        "Duffel-Version": DUFFEL_VERSION,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


# ── Mock data (fallback when no token) ───────────────────────

def _mock_flights(origin: str, destination: str, date: str) -> list[dict]:
    """Generate realistic mock flight data for development."""
    return [
        {
            "id": "off_mock_001",
            "airline": "Qantas",
            "flight_number": "QF11",
            "origin": origin,
            "destination": destination,
            "departure": f"{date}T08:00:00",
            "arrival": f"{date}T18:30:00",
            "duration_hours": 10.5,
            "stops": 0,
            "price_amount": "1100.00",
            "price_currency": "AUD",
            "cabin": "economy",
            "baggage": "30kg included",
        },
        {
            "id": "off_mock_002",
            "airline": "Jetstar",
            "flight_number": "JQ25",
            "origin": origin,
            "destination": destination,
            "departure": f"{date}T14:30:00",
            "arrival": f"{date}T23:45:00",
            "duration_hours": 14.25,
            "stops": 1,
            "stop_city": "Singapore",
            "price_amount": "650.00",
            "price_currency": "AUD",
            "cabin": "economy",
            "baggage": "20kg included",
        },
        {
            "id": "off_mock_003",
            "airline": "ANA",
            "flight_number": "NH826",
            "origin": origin,
            "destination": destination,
            "departure": f"{date}T22:00:00",
            "arrival": f"{date}T06:30:00+1",
            "duration_hours": 9.5,
            "stops": 0,
            "price_amount": "980.00",
            "price_currency": "AUD",
            "cabin": "economy",
            "baggage": "23kg x 2 included",
        },
    ]


def _duration_to_hours(iso_duration: str) -> float:
    """Convert ISO 8601 duration (e.g., 'PT10H30M') to decimal hours."""
    if not iso_duration or not iso_duration.startswith("PT"):
        return 0.0
    duration = iso_duration[2:]
    hours = 0.0
    if "H" in duration:
        h_part, _, duration = duration.partition("H")
        try:
            hours += float(h_part)
        except ValueError:
            pass
    if "M" in duration:
        m_part, _, _ = duration.partition("M")
        try:
            hours += float(m_part) / 60.0
        except ValueError:
            pass
    return round(hours, 2)


def _parse_duffel_offer(offer: dict) -> dict:
    """Transform Duffel offer into our simplified format."""
    slices = offer.get("slices", [{}])
    first_slice = slices[0] if slices else {}
    segments = first_slice.get("segments", [{}])
    first_segment = segments[0] if segments else {}
    last_segment = segments[-1] if segments else {}

    carrier = first_segment.get("operating_carrier", {}) or first_segment.get("marketing_carrier", {})
    airline = carrier.get("name", "Unknown")
    iata = carrier.get("iata_code", "")
    flight_no = first_segment.get("operating_carrier_flight_number") \
                or first_segment.get("marketing_carrier_flight_number", "")

    return {
        "id": offer.get("id", ""),
        "airline": airline,
        "flight_number": f"{iata}{flight_no}" if iata else str(flight_no),
        "origin": first_segment.get("origin", {}).get("iata_code", ""),
        "destination": last_segment.get("destination", {}).get("iata_code", ""),
        "departure": first_segment.get("departing_at", ""),
        "arrival": last_segment.get("arriving_at", ""),
        "duration_hours": _duration_to_hours(first_slice.get("duration", "")),
        "stops": max(0, len(segments) - 1),
        "price_amount": offer.get("total_amount", ""),
        "price_currency": offer.get("total_currency", ""),
        "cabin": (first_segment.get("passengers", [{}])[0].get("cabin_class")
                  if first_segment.get("passengers") else "economy"),
        "expires_at": offer.get("expires_at", ""),
    }


# ── MCP Tools ────────────────────────────────────────────────

@mcp.tool()
async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    cabin_class: str = "economy",
    max_price: float | None = None,
) -> dict:
    """
    Search for available flights between two cities using Duffel API.

    Args:
        origin: IATA airport code (e.g., MEL, SYD, LAX, JFK)
        destination: IATA airport code (e.g., NRT, HND, LHR)
        departure_date: Date in YYYY-MM-DD format
        adults: Number of adult passengers (default: 1)
        cabin_class: economy, premium_economy, business, first
        max_price: Maximum price filter (optional)

    Returns:
        Dictionary with flight options including price, duration, stops
    """
    if not DUFFEL_TOKEN:
        flights = _mock_flights(origin, destination, departure_date)
        if max_price:
            flights = [f for f in flights if float(f["price_amount"]) <= max_price]
        return {
            "source": "mock",
            "origin": origin,
            "destination": destination,
            "date": departure_date,
            "adults": adults,
            "results_count": len(flights),
            "flights": flights,
        }

    payload = {
        "data": {
            "slices": [
                {
                    "origin": origin,
                    "destination": destination,
                    "departure_date": departure_date,
                }
            ],
            "passengers": [{"type": "adult"} for _ in range(adults)],
            "cabin_class": cabin_class,
        }
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{DUFFEL_BASE}/air/offer_requests",
                headers=_duffel_headers(),
                json=payload,
                params={"return_offers": "true"},
            )

            if resp.status_code not in (200, 201):
                return {
                    "source": "duffel_error",
                    "error": f"HTTP {resp.status_code}",
                    "detail": resp.text[:500],
                    "fallback": "using mock data",
                    "flights": _mock_flights(origin, destination, departure_date),
                }

            data = resp.json()
            offers = data.get("data", {}).get("offers", [])
            parsed = [_parse_duffel_offer(o) for o in offers[:10]]

            if max_price:
                parsed = [
                    f for f in parsed
                    if f["price_amount"] and float(f["price_amount"]) <= max_price
                ]

            return {
                "source": "duffel",
                "origin": origin,
                "destination": destination,
                "date": departure_date,
                "adults": adults,
                "results_count": len(parsed),
                "offer_request_id": data.get("data", {}).get("id", ""),
                "flights": parsed,
            }

    except Exception as e:
        return {
            "source": "duffel_exception",
            "error": str(e),
            "fallback": "using mock data",
            "flights": _mock_flights(origin, destination, departure_date),
        }


@mcp.tool()
async def get_offer_details(offer_id: str) -> dict:
    """
    Get detailed information about a specific flight offer.
    Use this to refresh an offer's price before booking, as offers expire quickly.

    Args:
        offer_id: Offer ID from search results

    Returns:
        Full offer details including current price and expiry
    """
    if not DUFFEL_TOKEN:
        return {
            "source": "mock",
            "offer_id": offer_id,
            "available": True,
            "warning": "DUFFEL_ACCESS_TOKEN not set — returning mock data",
        }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                f"{DUFFEL_BASE}/air/offers/{offer_id}",
                headers=_duffel_headers(),
            )
            if resp.status_code == 200:
                return {"source": "duffel", **resp.json()}
            return {
                "source": "duffel_error",
                "status": resp.status_code,
                "error": resp.text[:500],
            }
    except Exception as e:
        return {"source": "duffel_exception", "error": str(e)}


@mcp.tool()
async def search_airports(query: str) -> dict:
    """
    Search for airports matching a city name or code.
    Helpful when the user gives a city name but you need an IATA code.

    Args:
        query: City name or partial airport name (e.g., "Melbourne", "Tokyo")

    Returns:
        List of matching airports with IATA codes and cities
    """
    if not DUFFEL_TOKEN:
        mock_db = {
            "melbourne": [{"iata_code": "MEL", "name": "Melbourne Tullamarine", "city": "Melbourne"}],
            "tokyo": [
                {"iata_code": "NRT", "name": "Narita International", "city": "Tokyo"},
                {"iata_code": "HND", "name": "Haneda", "city": "Tokyo"},
            ],
            "sydney": [{"iata_code": "SYD", "name": "Kingsford Smith", "city": "Sydney"}],
            "singapore": [{"iata_code": "SIN", "name": "Changi", "city": "Singapore"}],
        }
        key = query.lower().strip()
        results = mock_db.get(key, [])
        return {"source": "mock", "query": query, "results": results}

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{DUFFEL_BASE}/places/suggestions",
                headers=_duffel_headers(),
                params={"query": query},
            )
            if resp.status_code == 200:
                data = resp.json().get("data", [])
                results = [
                    {
                        "iata_code": p.get("iata_code", ""),
                        "name": p.get("name", ""),
                        "city": p.get("city_name", ""),
                        "type": p.get("type", ""),
                    }
                    for p in data
                    if p.get("iata_code")
                ][:10]
                return {"source": "duffel", "query": query, "results": results}
            return {
                "source": "duffel_error",
                "status": resp.status_code,
                "error": resp.text[:200],
            }
    except Exception as e:
        return {"source": "duffel_exception", "error": str(e)}


# ── Server entry point ───────────────────────────────────────

if __name__ == "__main__":
    import asyncio
    port = int(os.getenv("MCP_FLIGHT_SERVER_PORT", "3001"))
    print(f"[Flight MCP] Starting on port {port}")
    if DUFFEL_TOKEN:
        print(f"   Using Duffel API (token: {DUFFEL_TOKEN[:15]}...)")
    else:
        print("   No DUFFEL_ACCESS_TOKEN -- running with mock data")
    asyncio.run(mcp.run_sse_async(host="0.0.0.0", port=port))