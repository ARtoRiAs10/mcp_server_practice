# AUDIT — mcp_server_practice (SKILL.md Phase 0; Module B/D-adjacent: protocol server)

Detected: **empty repo** (README title only) named *MCP server practice* — built from the name: a working Model Context Protocol server speaking JSON-RPC 2.0 over stdio.

## Design decisions
- **Hand-written protocol, zero runtime deps** (`[]` in pyproject): `initialize` handshake → `notifications/initialized` → `tools/list`/`tools/call`/`ping`, JSON-RPC error codes (-32700 parse, -32600 invalid, -32601 method, -32602 params, -32603 internal). Deliberately no SDK so the practice repo shows the wire format; README documents the official `mcp` SDK path for production use.
- **Tool safety**: calculator uses an AST-whitelist evaluator (never `eval`); args type/range-validated; tool errors return `isError: true` results instead of crashing the loop.
- **Testable layers**: pure tools ↔ `McpServer.handle()` (in-process) ↔ stdio loop ↔ subprocess client E2E.

Gates: ruff ✓ | pytest 18 ✓ | bench ✓ (tools/list 2.2µs @13 tools, tools/call 15.7µs) | stdio + HTTP smoke ✓

## Extension pass (1.1.0)
- `tools_extra.py`: 8 more practice variants. `registry.py`: ToolRegistry + plugin auto-discovery (`plugins/*.py`, example shipped, duplicate names rejected) so learners add tools without touching server code. `resources.py`: resources/prompts primitives. HTTP transport variant (`--http`) reusing the same dispatch core; stdio remains primary (MCP-native).
Needs human: none. For real use, prefer the official Python MCP SDK (streamable HTTP transport, auth) — this repo is the from-scratch learning implementation.
