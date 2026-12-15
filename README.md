# mcp_server_practice — MCP server from scratch (JSON-RPC over stdio + HTTP variant)

A working [Model Context Protocol](https://modelcontextprotocol.io) server written by hand — no SDK — so you can see exactly what an MCP host sends and receives line by line. **13 tools**: the originals (`calculator`, `text_stats`, `now`, `unit_convert`), 8 practice variants (`hash_text`, `base64_codec`, `json_pretty`, `case_convert`, `word_frequency`, `uuid_generate`, `date_diff`, `csv_stats`), plus an example plugin tool (`greet`) — **and a plugin system so you can add your own MCP tools for practising anything** (plus `resources/*` and `prompts/*` primitives and an HTTP transport variant).

## Quick start
```bash
pip install -e .
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculator","arguments":{"expression":"6*7"}}}' \
  | python -m mcp_practice.server
# HTTP variant (same JSON-RPC core):  python -m mcp_practice.server --http 8000   ->  POST /mcp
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
| `tools/list` dispatch | no server existed | **2.2 µs/call** (13 tools, in-process, 5000 calls) |
| `tools/call` calculator | — | **15.7 µs/call** |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| Empty repo (title only) | Working MCP server | Implemented JSON-RPC lifecycle (`initialize` → `tools/list`/`tools/call`/`ping`) + 4 tools in `src/mcp_practice/` |
| `eval()` would be the naive calculator | Injection-proof calculator | AST-whitelist evaluator — `__import__('os')` rejected by test (BDD scenario) |
| Protocol behaviour unknowable | Spec-shaped errors | JSON-RPC codes: -32700/-32600/-32601/-32602/-32603, notifications get no response |
| Plugin learning-curve (edit server code per tool) | Drop-in practice tools | `ToolRegistry.load_plugins()` auto-discovers `plugins/*.py`; example plugin ships and is tested |
| 4 tools only | **13 tools + resources + prompts + HTTP variant** | Variant tools in `tools_extra.py`; `resources/*`/`prompts/*` methods; `--http` transport sharing one core |
| 0 tests | **18 tests** | Unit (tools/variants/plugins) + protocol + subprocess stdio E2E + HTTP transport + BDD Gherkin |

## Add your own MCP tool (practice anything)
1. Copy `src/mcp_practice/plugins/example_greet.py` to `src/mcp_practice/plugins/my_tool.py`.
2. Implement `register(registry)` calling `registry.add_tool(schema, handler)` — handler takes an args dict, returns a JSON-able dict.
3. Restart the server: your tool appears in `tools/list` automatically (duplicate names are rejected). No server changes needed.

Also included: MCP **resources** (`resources/list|read`: `practice://info`, `practice://tools-catalog`) and **prompts** (`prompts/list|get`: explain_for_beginner, summarize_text), and both transports — stdio (default) and HTTP (`--http PORT`, `POST /mcp`).

## Architecture
```mermaid
flowchart LR
  HOST["MCP host / client.py"] -->|"newline JSON-RPC 2.0 (stdio)"| SRV["server.py<br/>McpServer.handle + serve_stdio"]
  SRV --> TOOLS["tools.py<br/>calculator · text_stats · now · unit_convert"]
```
Layers: pure tools (`tools.py`, `tools_extra.py`) → `ToolRegistry` (+ plugins) → server core (tools/resources/prompts) → stdio/HTTP transports. Zero runtime dependencies.

**Production note:** for real deployments use the official Python `mcp` SDK (HTTP/streamable transport, auth, sampling). This repo is the from-scratch implementation for learning the protocol — see [AUDIT.md](AUDIT.md).

## Deployment
MCP stdio servers don't listen on ports — the host spawns them. Ships a non-root `Dockerfile` with the server as entrypoint for containerised hosts: `docker build -t mcp-practice .` then run with your client's stdio wiring. Local install (`pip install -e .`, console script `mcp-practice-server`) is the primary path.

## Docs & license
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
