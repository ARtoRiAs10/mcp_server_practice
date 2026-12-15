"""Variants + plugin system + resources/prompts + HTTP transport."""
import hashlib
import json
import threading
import urllib.request

import pytest

from mcp_practice.registry import ToolRegistry
from mcp_practice.server import McpServer
from mcp_practice.tools_extra import call_extra


def test_hash_and_base64_round_trip():
    d = call_extra("hash_text", {"text": "abc"})["digest"]
    assert d == hashlib.sha256(b"abc").hexdigest()
    enc = call_extra("base64_codec", {"text": "hello", "mode": "encode"})["result"]
    assert call_extra("base64_codec", {"text": enc, "mode": "decode"})["result"] == "hello"
    with pytest.raises(ValueError):
        call_extra("base64_codec", {"text": "!!!", "mode": "decode"})

def test_case_wordfreq_uuid_date_csv():
    assert call_extra("case_convert", {"text": "Hello World", "style": "snake"})["result"] == "hello_world"
    assert call_extra("word_frequency", {"text": "a b a c a", "top_n": 2})["top"][0] == ("a", 3)
    u1 = call_extra("uuid_generate", {"name": "same"})["uuid"]
    u2 = call_extra("uuid_generate", {"name": "same"})["uuid"]
    assert u1 == u2  # UUID5 deterministic
    assert call_extra("date_diff", {"from": "2024-01-01", "to": "2024-01-31"})["days"] == 30
    stats = call_extra("csv_stats", {"csv": "x,y\n1,10\n3,20"})["columns"]
    assert stats["x"]["mean"] == 2.0 and stats["y"]["max"] == 20.0

def test_plugin_tool_registered():
    reg = ToolRegistry()
    assert "greet" in reg.handlers
    assert reg.call("greet", {"name": "Dev"})["message"].startswith("Hello, Dev")

def test_duplicate_tool_registration_rejected():
    reg = ToolRegistry()
    with pytest.raises(ValueError, match="duplicate"):
        reg.add_tool({"name": "calculator"}, lambda a: {})

def test_resources_and_prompts_methods():
    s = McpServer()
    r = s.handle({"jsonrpc": "2.0", "id": 1, "method": "resources/read", "params": {"uri": "practice://info"}})
    assert "tool_count" in r["result"]["contents"][0]["text"]
    p = s.handle({"jsonrpc": "2.0", "id": 2, "method": "prompts/get",
                  "params": {"name": "summarize_text", "arguments": {"text": "some text"}}})
    assert "three bullet" in p["result"]["messages"][0]["content"]["text"]
    assert s.handle({"jsonrpc": "2.0", "id": 3, "method": "resources/read",
                     "params": {"uri": "nope://x"}})["error"]["code"] == -32602

def test_http_transport_variant():
    import socket
    sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
    srv = McpServer()
    t = threading.Thread(target=srv.serve_http, args=(port,), daemon=True); t.start()
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=5) as r:
        assert json.loads(r.read())["status"] == "ok"
    req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp",
                                 data=json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        assert json.loads(r.read())["result"] == {}
