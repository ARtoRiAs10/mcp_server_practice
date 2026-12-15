"""Minimal MCP client for testing/manual use: spawns the server over stdio and
speaks the same JSON-RPC protocol (initialize -> tools/list -> tools/call)."""
import json
import subprocess
import sys


class McpClient:
    def __init__(self, command=None):
        self.command = command or [sys.executable, "-m", "mcp_practice.server"]
        self.proc = subprocess.Popen(self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self._id = 0

    def request(self, method, params=None):
        self._id += 1
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def notify(self, method):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n"); self.proc.stdin.flush()

    def initialize(self):
        r = self.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "practice-client", "version": "1.0.0"}})
        self.notify("notifications/initialized")
        return r["result"]

    def list_tools(self): return self.request("tools/list")["result"]["tools"]
    def read_resource(self, uri): return self.request("resources/read", {"uri": uri})["result"]
    def get_prompt(self, name, arguments=None): return self.request("prompts/get", {"name": name, "arguments": arguments or {}})["result"]
    def call(self, name, arguments): return self.request("tools/call", {"name": name, "arguments": arguments})["result"]
    def close(self):
        self.proc.stdin.close(); self.proc.wait(timeout=5)
