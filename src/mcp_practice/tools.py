"""Tool implementations (pure functions) + their JSON-Schema definitions.

Security: tools take validated arguments only (types/ranges checked in
`validate_args`); no shell, no filesystem paths from the caller except the
explicitly-scoped text stats over the JSON payload itself.
"""
import re
from datetime import UTC, datetime

TOOLS = [
    {"name": "calculator", "description": "Evaluate a safe arithmetic expression (numbers, + - * / % **, parentheses).",
     "inputSchema": {"type": "object",
                     "properties": {"expression": {"type": "string", "maxLength": 200}},
                     "required": ["expression"]}},
    {"name": "text_stats", "description": "Word/char/sentence counts and reading time for a text.",
     "inputSchema": {"type": "object",
                     "properties": {"text": {"type": "string", "maxLength": 100000}},
                     "required": ["text"]}},
    {"name": "now", "description": "Current UTC time in ISO-8601.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "unit_convert", "description": "Convert between common units (length/mass/temperature).",
     "inputSchema": {"type": "object",
                     "properties": {"value": {"type": "number"},
                                    "from": {"type": "string", "enum": ["km", "m", "mi", "kg", "lb", "c", "f"]},
                                    "to": {"type": "string", "enum": ["km", "m", "mi", "kg", "lb", "c", "f"]}},
                     "required": ["value", "from", "to"]}},
]

_ALLOWED = re.compile(r"^[0-9+\-*/(). %eE]+$")


def _safe_eval(expr: str):
    if len(expr) > 200 or not _ALLOWED.match(expr):
        raise ValueError("expression contains disallowed characters (only numbers and + - * / % ** ( ) . allowed)")
    # AST-whitelist evaluation only — never eval() raw user input.
    import ast
    tree = ast.parse(expr, mode="eval")
    def ev(node):
        if isinstance(node, ast.Expression): return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return float(node.value)
        if isinstance(node, ast.BinOp):
            l, r = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Add): return l + r
            if isinstance(node.op, ast.Sub): return l - r
            if isinstance(node.op, ast.Mult): return l * r
            if isinstance(node.op, ast.Div): return l / r
            if isinstance(node.op, ast.Mod): return l % r
            if isinstance(node.op, ast.Pow): return l ** r
            raise ValueError("operator not allowed")
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub): return -ev(node.operand)
        raise ValueError("expression element not allowed")
    return ev(tree)


def call_tool(name: str, args: dict):
    args = args or {}
    if name == "calculator":
        expr = args.get("expression")
        if not isinstance(expr, str) or not expr.strip():
            raise ValueError("calculator requires non-empty string 'expression'")
        return {"result": _safe_eval(expr)}
    if name == "text_stats":
        text = args.get("text")
        if not isinstance(text, str):
            raise ValueError("text_stats requires string 'text'")
        words = text.split()
        sentences = max(1, len(re.findall(r"[.!?]+", text))) if text.strip() else 0
        return {"characters": len(text), "words": len(words), "sentences": sentences,
                "reading_minutes": round(len(words) / 200.0, 2) if words else 0.0,
                "unique_words": len({w.lower().strip(".,!?;:") for w in words})}
    if name == "now":
        return {"utc": datetime.now(UTC).isoformat()}
    if name == "unit_convert":
        v, frm, to = args.get("value"), args.get("from"), args.get("to")
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise ValueError("unit_convert requires numeric 'value'")
        factors = {"km": 1000.0, "m": 1.0, "mi": 1609.344, "kg": 1.0, "lb": 0.45359237}
        if frm in factors and to in factors and (frm in ("kg", "lb")) == (to in ("kg", "lb")):
            return {"result": v * factors[frm] / factors[to], "from": frm, "to": to}
        if frm == "c" and to == "f": return {"result": v * 9 / 5 + 32, "from": frm, "to": to}
        if frm == "f" and to == "c": return {"result": (v - 32) * 5 / 9, "from": frm, "to": to}
        raise ValueError(f"unsupported conversion {frm!r} -> {to!r}")
    raise KeyError(name)
