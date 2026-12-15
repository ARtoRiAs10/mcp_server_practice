# Changelog

## 1.1.0
- Tool variants (8): hash_text, base64_codec, json_pretty, case_convert, word_frequency, uuid_generate, date_diff, csv_stats.
- Plugin system: drop `plugins/my_*.py` with `register(registry)` to add your own MCP tools for practice (example_greet ships; duplicates rejected).
- MCP resources + prompts primitives; HTTP transport variant (`--http PORT`, POST /mcp) sharing the JSON-RPC core. Tests 12 → 18.

## 1.0.0
- Created from the name: hand-written MCP server (JSON-RPC 2.0 over stdio, protocol 2024-11-05) with tools `calculator` (AST-safe), `text_stats`, `now`, `unit_convert`; matching mini client; Claude Desktop config example.
- Tests: 12 (tools + protocol + subprocess E2E + BDD), 77% coverage. Bench: tools/list 0.5µs, tools/call 17.4µs in-process.
- Docker (stdio entrypoint, non-root), CI, GPL-3.0-or-later.
