"""
Start all MCP servers for the Trip Planner.
Launches each MCP server as a subprocess.

Usage: python -m scripts.start_mcp_servers
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

# MCP server definitions
MCP_SERVERS = [
    {
        "name": "Flight Search",
        "module": "src.mcp_servers.flight_server.server",
        "port_env": "MCP_FLIGHT_SERVER_PORT",
        "default_port": 3001,
    },
    {
        "name": "Hotel Search",
        "module": "src.mcp_servers.hotel_server.server",
        "port_env": "MCP_HOTEL_SERVER_PORT",
        "default_port": 3002,
    },
    {
        "name": "Weather Forecast",
        "module": "src.mcp_servers.weather_server.server",
        "port_env": "MCP_WEATHER_SERVER_PORT",
        "default_port": 3003,
    },
    {
        "name": "Currency Exchange",
        "module": "src.mcp_servers.currency_server.server",
        "port_env": "MCP_CURRENCY_SERVER_PORT",
        "default_port": 3004,
    },
]


def start_servers():
    """Start all MCP servers and manage their lifecycle."""
    processes: list[subprocess.Popen] = []
    project_root = Path(__file__).parent.parent

    print("=" * 60)
    print("🚀 Starting MCP Servers for Trip Planner")
    print("=" * 60)

    for server in MCP_SERVERS:
        port = int(os.getenv(server["port_env"], str(server["default_port"])))
        env = {**os.environ, server["port_env"]: str(port)}

        print(f"\n  Starting {server['name']} on port {port}...")
        proc = subprocess.Popen(
            [sys.executable, "-m", server["module"]],
            cwd=str(project_root),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        processes.append(proc)
        print(f"  ✅ {server['name']} — PID {proc.pid} — http://localhost:{port}/mcp")
        time.sleep(0.5)

    print("\n" + "=" * 60)
    print("✅ All MCP servers running. Press Ctrl+C to stop.")
    print("=" * 60 + "\n")

    # Handle graceful shutdown
    def shutdown(signum, frame):
        print("\n\n🛑 Shutting down MCP servers...")
        for proc in processes:
            proc.terminate()
        for proc in processes:
            proc.wait(timeout=5)
        print("✅ All servers stopped.")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    # Wait for any process to exit
    try:
        while True:
            for i, proc in enumerate(processes):
                ret = proc.poll()
                if ret is not None:
                    print(f"⚠️  {MCP_SERVERS[i]['name']} exited with code {ret}")
            time.sleep(2)
    except KeyboardInterrupt:
        shutdown(None, None)


if __name__ == "__main__":
    start_servers()
