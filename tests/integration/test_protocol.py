"""Protocol tests in-process (no subprocess): lifecycle + JSON-RPC error codes."""
from mcp_practice.server import McpServer


def _srv(): return McpServer()
def _call(srv, method, params=None, mid=1):
    return srv.handle({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}})


def test_initialize_handshake():
    r = _call(_srv(), "initialize", {"protocolVersion": "2024-11-05"})
    assert r["result"]["serverInfo"]["name"] == "mcp-practice"
    assert "tools" in r["result"]["capabilities"]

def test_tools_list_and_call():
    s = _srv()
    tools = _call(s, "tools/list")["result"]["tools"]
    names = {t["name"] for t in tools}
    assert {"calculator", "text_stats", "now", "unit_convert"} <= names  # originals still present
    assert len(names) >= 12  # + variants (hash/base64/json/case/wordfreq/uuid/date/csv) + plugin greet
    out = _call(s, "tools/call", {"name": "calculator", "arguments": {"expression": "6*7"}})
    assert not out["result"]["isError"] and "42" in out["result"]["content"][0]["text"]

def test_unknown_tool_and_method_error_codes():
    s = _srv()
    assert _call(s, "tools/call", {"name": "nope", "arguments": {}})["error"]["code"] == -32602
    assert _call(s, "no/such/method")["error"]["code"] == -32601

def test_tool_error_is_result_not_crash():
    r = _call(_srv(), "tools/call", {"name": "calculator", "arguments": {"expression": "1/0"}})
    assert r["result"]["isError"] is True

def test_notifications_get_no_response():
    assert _srv().handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
