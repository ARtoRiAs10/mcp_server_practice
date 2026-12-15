# Security & OWASP checklist

Report via GitHub Security Advisories. MCP stdio servers are spawned by a trusted local host — but tool arguments are still untrusted input.

| OWASP 2021 | Control |
|---|---|
| A03 Injection | Calculator evaluates via AST whitelist (ints/floats + `+ - * / % **` only); `__import__`, calls, names, semicolons are rejected (tested). No shell/filesystem/network tools exist in this practice set. |
| A05 Misconfiguration | No listening port, no secrets, no env config. Docker runs non-root. |
| A04 Insecure design | Argument length caps (expression 200 chars, text 100k) in schemas + runtime checks; unknown tools → -32602, never silent success. |
| A06 Components | Zero runtime dependencies; dev-only pytest/ruff, Dependabot weekly. |
| A09 Errors | JSON-RPC errors carry codes/messages only; tool exceptions become `isError` results, server loop survives malformed lines (-32700). |
| Production note | A stdio server inherits the host user's privileges by design (MCP threat model) — only connect hosts/tools you trust; for remote use, use SDK HTTP transport + auth (see AUDIT.md). |
