"""MCP server: stdio (primary) + HTTP (variant) transports, one JSON-RPC core.

Transports:
- stdio (default): newline-delimited JSON-RPC — what MCP hosts spawn.
- HTTP variant (`python -m mcp_practice.server --http 8000`): POST /mcp with a
  JSON-RPC body returns the JSON-RPC response (stateless subset; notifications -> 202).
Methods: initialize, ping, tools/list, tools/call, resources/list, resources/read,
prompts/list, prompts/get. JSON-RPC codes: -32700 parse, -32600 invalid,
-32601 method, -32602 params, -32603 internal.
"""
import json
import sys

from . import PROTOCOL_VERSION, SERVER_NAME, __version__
from .registry import ToolRegistry
from .resources import PROMPTS, RESOURCES, get_prompt, read_resource


class McpServer:
    def __init__(self, registry: ToolRegistry | None = None):
        self.registry = registry or ToolRegistry()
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
                          "capabilities": {"tools": {"listChanged": False}, "resources": {}, "prompts": {}},
                          "serverInfo": {"name": SERVER_NAME, "version": __version__}}
            elif method == "notifications/initialized":
                return None
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": sorted(self.registry.list_tools(), key=lambda t: t["name"])}
            elif method == "tools/call":
                name = params.get("name"); arguments = params.get("arguments") or {}
                if name not in self.registry.handlers:
                    return self._err(mid, -32602, f"Unknown tool: {name!r}")
                try:
                    out = self.registry.call(name, arguments)
                    result = {"content": [{"type": "text", "text": json.dumps(out)}], "isError": False}
                except (ValueError, ZeroDivisionError, KeyError) as e:
                    result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
            elif method == "resources/list":
                result = {"resources": RESOURCES}
            elif method == "resources/read":
                uri = params.get("uri", "")
                try:
                    result = read_resource(uri, self.registry)
                except KeyError:
                    return self._err(mid, -32602, f"Unknown resource: {uri!r}")
            elif method == "prompts/list":
                result = {"prompts": PROMPTS}
            elif method == "prompts/get":
                pname = params.get("name", "")
                try:
                    result = get_prompt(pname, params.get("arguments") or {})
                except KeyError:
                    return self._err(mid, -32602, f"Unknown prompt: {pname!r}")
                except ValueError as e:
                    return self._err(mid, -32602, str(e))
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
                outfile.write(json.dumps(self._err(None, -32700, "Parse error")) + "\n"); outfile.flush(); continue
            resp = self.handle(msg)
            if resp is not None:
                outfile.write(json.dumps(resp) + "\n"); outfile.flush()

    def serve_http(self, port: int = 8000):
        """HTTP variant (practice): POST /mcp JSON-RPC; GET /healthz -> ok JSON."""
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        server_core = self

        class Handler(BaseHTTPRequestHandler):
            def _send(self, code, obj):
                body = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers(); self.wfile.write(body)

            def do_GET(self):
                if self.path == "/healthz":
                    self._send(200, {"status": "ok", "tools": len(server_core.registry.list_tools())})
                else:
                    self._send(404, {"error": "not found (POST /mcp)"})

            def do_POST(self):
                if self.path != "/mcp":
                    self._send(404, {"error": "not found"}); return
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length) if length else b""
                try:
                    msg = json.loads(raw or b"{}")
                except json.JSONDecodeError:
                    self._send(400, server_core._err(None, -32700, "Parse error")); return
                resp = server_core.handle(msg)
                if resp is None:
                    self.send_response(202); self.end_headers()
                else:
                    self._send(200, resp)

            def log_message(self, fmt, *args):
                pass

        ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    srv = McpServer()
    if "--http" in argv:
        port = 8000
        i = argv.index("--http")
        if i + 1 < len(argv):
            port = int(argv[i + 1])
        srv.serve_http(port)
    else:
        srv.serve_stdio()


if __name__ == "__main__":
    main()
