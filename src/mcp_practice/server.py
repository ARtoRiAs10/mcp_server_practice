"""MCP server over stdio: newline-delimited JSON-RPC 2.0.

Lifecycle (MCP spec): client sends `initialize` -> server replies with
protocolVersion/capabilities/serverInfo -> client sends `notifications/initialized`
-> then `tools/list` / `tools/call` / `ping`. Unknown methods get -32601,
malformed params -32602, handler errors -32603 (JSON-RPC standard codes).
Notifications (no `id`) never receive a response.
"""
import json
import sys

from . import PROTOCOL_VERSION, SERVER_NAME, __version__
from .tools import TOOLS, call_tool


class McpServer:
    def __init__(self, tools=TOOLS, caller=call_tool):
        self.tools, self.caller = tools, caller
        self.initialized = False

    def handle(self, msg: dict) -> dict | None:
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            return self._err(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid Request: expected JSON-RPC 2.0 object")
        method, mid = msg.get("method"), msg.get("id")
        is_notification = mid is None
        params = msg.get("params") or {}
        try:
            if method == "initialize":
                self.initialized = True
                result = {"protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                          "capabilities": {"tools": {"listChanged": False}},
                          "serverInfo": {"name": SERVER_NAME, "version": __version__}}
            elif method == "notifications/initialized":
                return None
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.tools}
            elif method == "tools/call":
                name = params.get("name"); arguments = params.get("arguments") or {}
                if name not in {t["name"] for t in self.tools}:
                    return self._err(mid, -32602, f"Unknown tool: {name!r}")
                try:
                    out = self.caller(name, arguments)
                    result = {"content": [{"type": "text", "text": json.dumps(out)}], "isError": False}
                except (ValueError, ZeroDivisionError) as e:
                    result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
            else:
                if is_notification:
                    return None
                return self._err(mid, -32601, f"Method not found: {method!r}")
        except Exception as e:  # noqa: BLE001 - a JSON-RPC server must not die on one bad message; error becomes -32603
            if is_notification:
                return None
            return self._err(mid, -32603, f"Internal error: {e}")
        if is_notification:
            return None
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    @staticmethod
    def _err(mid, code, message):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}

    def serve_stdio(self, infile=None, outfile=None):
        infile, outfile = infile or sys.stdin, outfile or sys.stdout
        for line in infile:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                resp = self._err(None, -32700, "Parse error")
                outfile.write(json.dumps(resp) + "\n"); outfile.flush(); continue
            resp = self.handle(msg)
            if resp is not None:
                outfile.write(json.dumps(resp) + "\n"); outfile.flush()


def main():
    McpServer().serve_stdio()


if __name__ == "__main__":
    main()
