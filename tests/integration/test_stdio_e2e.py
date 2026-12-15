"""End-to-end over a real subprocess pipe (the way MCP clients drive it)."""
import sys

from mcp_practice.client import McpClient


def test_stdio_round_trip():
    c = McpClient([sys.executable, "-m", "mcp_practice.server"])
    try:
        info = c.initialize()
        assert info["serverInfo"]["name"] == "mcp-practice"
        assert len(c.list_tools()) >= 12
        r = c.call("text_stats", {"text": "one two three"})
        assert '"words": 3' in r["content"][0]["text"]
    finally:
        c.close()
