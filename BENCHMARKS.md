# Benchmarks — mcp_server_practice

Reproduce: `PYTHONPATH=src python benchmarks/bench.py` (in-process dispatch; stdio/IPC overhead excluded and stated).

| Operation | Calls | Before (4 tools) | After (13 tools incl. plugin) |
|---|---|---|---|
| `tools/list` | 5,000 | 0.5 µs/call | **2.2 µs/call** (list grew 4 → 13 tools; still negligible) |
| `tools/call` calculator | 5,000 | 17.4 µs/call | **15.7 µs/call** |

Interpretation: dispatch stays negligible next to process/IPC and tool work at both
sizes; the calculator's AST-whitelist evaluation dominates. HTTP-variant and stdio
round trips are correctness-tested, not micro-timed (container jitter would mislead).
