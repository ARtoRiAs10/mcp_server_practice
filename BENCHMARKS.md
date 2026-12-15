# Benchmarks — mcp_server_practice

Reproduce: `PYTHONPATH=src python benchmarks/bench.py` (in-process dispatch; stdio/IPC overhead excluded and stated).

| Operation | Calls | Total | Per call |
|---|---|---|---|
| `tools/list` | 5,000 | 0.003 s | **0.5 µs** |
| `tools/call` (calculator) | 5,000 | 0.087 s | **17.4 µs** |

Interpretation: protocol dispatch is negligible next to process/IPC and tool work; the
calculator's AST-whitelist evaluation dominates the 17.4 µs. Before (template README
only): no server, no measurable protocol behaviour — this bench is new.
End-to-end stdio round trip is covered by `tests/integration/test_stdio_e2e.py` (correctness, not timed here to avoid flaky CI numbers).
