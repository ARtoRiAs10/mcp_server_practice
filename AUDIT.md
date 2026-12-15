# AUDIT — mcp_server_practice (SKILL.md Phase 0; Module B/D-adjacent: protocol server)

Detected: **empty repo** (README title only) named *MCP server practice* — built from the name: a working Model Context Protocol server speaking JSON-RPC 2.0 over stdio.

## Design decisions
- **Hand-written protocol, zero runtime deps** (`[]` in pyproject): `initialize` handshake → `notifications/initialized` → `tools/list`/`tools/call`/`ping`, JSON-RPC error codes (-32700 parse, -32600 invalid, -32601 method, -32602 params, -32603 internal). Deliberately no SDK so the practice repo shows the wire format; README documents the official `mcp` SDK path for production use.
- **Tool safety**: calculator uses an AST-whitelist evaluator (never `eval`); args type/range-validated; tool errors return `isError: true` results instead of crashing the loop.
- **Testable layers**: pure tools ↔ `McpServer.handle()` (in-process) ↔ stdio loop ↔ subprocess client E2E.

Gates: ruff ✓ | pytest 12 ✓ (77% cov; uncovered = stdio plumbing branches) | bench ✓ | manual stdio smoke ✓ (initialize+tools/call shown in README)
Needs human: none. For real use, prefer the official Python MCP SDK (streamable HTTP transport, auth) — this repo is the from-scratch learning implementation.
