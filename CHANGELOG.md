# Changelog

## 1.0.0
- Created from the name: hand-written MCP server (JSON-RPC 2.0 over stdio, protocol 2024-11-05) with tools `calculator` (AST-safe), `text_stats`, `now`, `unit_convert`; matching mini client; Claude Desktop config example.
- Tests: 12 (tools + protocol + subprocess E2E + BDD), 77% coverage. Bench: tools/list 0.5µs, tools/call 17.4µs in-process.
- Docker (stdio entrypoint, non-root), CI, GPL-3.0-or-later.
