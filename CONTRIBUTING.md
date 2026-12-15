# Contributing

```bash
pip install -e . -r requirements-dev.txt
ruff check . && PYTHONPATH=src python -m pytest -q --cov=src/mcp_practice
PYTHONPATH=src python benchmarks/bench.py
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | PYTHONPATH=src python -m mcp_practice.server
```

New tools: add schema + pure handler in `tools.py`, validate every argument, add unit + protocol tests. Never `eval` tool input. GPL-3.0-or-later.
