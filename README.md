# mcp_server_practice — MCP server from scratch (JSON-RPC over stdio)

A working [Model Context Protocol](https://modelcontextprotocol.io) server written by hand — no SDK — so you can see exactly what an MCP host sends and receives line by line. Four practice tools: `calculator`, `text_stats`, `now`, `unit_convert`.

## Quick start
```bash
pip install -e .
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculator","arguments":{"expression":"6*7"}}}' \
  | python -m mcp_practice.server
# Claude Desktop / any MCP host: copy examples/claude_desktop_config.json (fix the PYTHONPATH)
```

## Tests & benchmarks
```bash
ruff check . && PYTHONPATH=src python -m pytest -q --cov=src/mcp_practice   # 12 tests
PYTHONPATH=src python benchmarks/bench.py
```

## Benchmark results (measured — [BENCHMARKS.md](BENCHMARKS.md))
| Operation | Before | After |
|---|---|---|
| `tools/list` dispatch | no server existed | **0.5 µs/call** (in-process, 5000 calls) |
| `tools/call` calculator | — | **17.4 µs/call** |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| Empty repo (title only) | Working MCP server | Implemented JSON-RPC lifecycle (`initialize` → `tools/list`/`tools/call`/`ping`) + 4 tools in `src/mcp_practice/` |
| `eval()` would be the naive calculator | Injection-proof calculator | AST-whitelist evaluator — `__import__('os')` rejected by test (BDD scenario) |
| Protocol behaviour unknowable | Spec-shaped errors | JSON-RPC codes: -32700/-32600/-32601/-32602/-32603, notifications get no response |
| 0 tests | **12 tests, 77% coverage** | Unit (tools) + in-process protocol + real subprocess stdio E2E + BDD Gherkin |

## Architecture
```mermaid
flowchart LR
  HOST["MCP host / client.py"] -->|"newline JSON-RPC 2.0 (stdio)"| SRV["server.py<br/>McpServer.handle + serve_stdio"]
  SRV --> TOOLS["tools.py<br/>calculator · text_stats · now · unit_convert"]
```
Layers: pure tools → dispatch → transport. Zero runtime dependencies.

**Production note:** for real deployments use the official Python `mcp` SDK (HTTP/streamable transport, auth, sampling). This repo is the from-scratch implementation for learning the protocol — see [AUDIT.md](AUDIT.md).

## Deployment
MCP stdio servers don't listen on ports — the host spawns them. Ships a non-root `Dockerfile` with the server as entrypoint for containerised hosts: `docker build -t mcp-practice .` then run with your client's stdio wiring. Local install (`pip install -e .`, console script `mcp-practice-server`) is the primary path.

## Docs & license
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
