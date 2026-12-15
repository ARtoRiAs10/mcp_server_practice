"""More tool variants for practice: hashing, encodings, ids, text transforms, CSV stats.
import binascii
Same contract as tools.py: pure functions, validated args, no I/O, no shell."""
import base64
import csv
import hashlib
import io
import json
import re
import uuid
from collections import Counter
from datetime import date

EXTRA_TOOLS = [
    {"name": "hash_text", "description": "SHA-256/MD5 hex digest of text.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "maxLength": 100000},
                                                      "algorithm": {"type": "string", "enum": ["sha256", "md5"]}}, "required": ["text"]}},
    {"name": "base64_codec", "description": "Base64 encode or decode text (UTF-8).",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "maxLength": 100000},
                                                      "mode": {"type": "string", "enum": ["encode", "decode"]}}, "required": ["text", "mode"]}},
    {"name": "json_pretty", "description": "Validate and pretty-print JSON text.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "maxLength": 100000}}, "required": ["text"]}},
    {"name": "case_convert", "description": "Convert text case: upper/lower/title/snake/kebab/camel.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "maxLength": 10000},
                                                      "style": {"type": "string", "enum": ["upper", "lower", "title", "snake", "kebab", "camel"]}}, "required": ["text", "style"]}},
    {"name": "word_frequency", "description": "Top-N word frequencies in text.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "maxLength": 100000},
                                                      "top_n": {"type": "integer", "minimum": 1, "maximum": 100}}, "required": ["text"]}},
    {"name": "uuid_generate", "description": "Generate a random UUID4 (optionally seeded namespace UUID5 names).",
     "inputSchema": {"type": "object", "properties": {"name": {"type": "string", "maxLength": 200}}, "required": []}},
    {"name": "date_diff", "description": "Days between two ISO dates (YYYY-MM-DD).",
     "inputSchema": {"type": "object", "properties": {"from": {"type": "string"}, "to": {"type": "string"}}, "required": ["from", "to"]}},
    {"name": "csv_stats", "description": "Summarise numeric columns of CSV text (count/mean/min/max).",
     "inputSchema": {"type": "object", "properties": {"csv": {"type": "string", "maxLength": 200000}}, "required": ["csv"]}},
]


def _req_str(args, key, max_len=100000):
    v = args.get(key)
    if not isinstance(v, str) or len(v) > max_len:
        raise ValueError(f"'{key}' must be a string up to {max_len} chars")
    return v


def call_extra(name: str, args: dict):
    args = args or {}
    if name == "hash_text":
        text = _req_str(args, "text"); algo = args.get("algorithm", "sha256")
        if algo not in ("sha256", "md5"): raise ValueError("algorithm must be sha256|md5")
        return {"digest": hashlib.new(algo, text.encode()).hexdigest(), "algorithm": algo}
    if name == "base64_codec":
        text = _req_str(args, "text"); mode = args.get("mode")
        if mode == "encode": return {"result": base64.b64encode(text.encode()).decode()}
        if mode == "decode":
            try: return {"result": base64.b64decode(text, validate=True).decode()}
            except (binascii.Error, UnicodeDecodeError, ValueError) as e: raise ValueError(f"invalid base64: {e}")
        raise ValueError("mode must be encode|decode")
    if name == "json_pretty":
        text = _req_str(args, "text")
        try: obj = json.loads(text)
        except json.JSONDecodeError as e: raise ValueError(f"invalid JSON at char {e.pos}: {e.msg}")
        return {"result": json.dumps(obj, indent=2, ensure_ascii=False)}
    if name == "case_convert":
        text = _req_str(args, "text", 10000); style = args.get("style")
        words = re.findall(r"[A-Za-z0-9]+", text.lower())
        if style == "upper": return {"result": text.upper()}
        if style == "lower": return {"result": text.lower()}
        if style == "title": return {"result": text.title()}
        if style == "snake": return {"result": "_".join(words)}
        if style == "kebab": return {"result": "-".join(words)}
        if style == "camel": return {"result": (words[0] if words else "") + "".join(w.title() for w in words[1:])}
        raise ValueError("style must be upper|lower|title|snake|kebab|camel")
    if name == "word_frequency":
        text = _req_str(args, "text"); n = args.get("top_n", 10)
        if not isinstance(n, int) or not 1 <= n <= 100: raise ValueError("top_n must be int 1..100")
        counts = Counter(re.findall(r"[a-z0-9']+", text.lower()))
        return {"top": counts.most_common(n)}
    if name == "uuid_generate":
        ns_name = args.get("name")
        if ns_name is None: return {"uuid": str(uuid.uuid4()), "version": 4}
        if not isinstance(ns_name, str) or len(ns_name) > 200: raise ValueError("name must be string <=200 chars")
        return {"uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, ns_name)), "version": 5}
    if name == "date_diff":
        try:
            a = date.fromisoformat(_req_str(args, "from", 20)); b = date.fromisoformat(_req_str(args, "to", 20))
        except ValueError as e: raise ValueError(f"dates must be YYYY-MM-DD: {e}")
        return {"days": (b - a).days}
    if name == "csv_stats":
        text = _req_str(args, "csv", 200000)
        rows = list(csv.DictReader(io.StringIO(text)))
        if not rows: raise ValueError("empty CSV")
        out = {}
        for col in rows[0]:
            vals = []
            for r in rows:
                try: vals.append(float(r[col]))
                except (TypeError, ValueError): pass
            if vals:
                out[col] = {"count": len(vals), "mean": round(sum(vals)/len(vals), 4), "min": min(vals), "max": max(vals)}
        return {"columns": out, "rows": len(rows)}
    raise KeyError(name)
