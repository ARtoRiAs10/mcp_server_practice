"""Benchmarks — in-process JSON-RPC round trips (no subprocess/IPC overhead).
Run: PYTHONPATH=src python benchmarks/bench.py"""
import sys
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mcp_practice.server import McpServer

srv = McpServer()
srv.handle({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}})

def tools_list():
    srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})

def tool_call():
    srv.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": "calculator", "arguments": {"expression": "12*3+4"}}})

for name, fn in [("tools/list", tools_list), ("tools/call calculator", tool_call)]:
    n = 5000
    dt = timeit.timeit(fn, number=n)
    print(f"{name}: {dt:.3f}s for {n} calls ({dt/n*1e6:.1f} us/call)")
