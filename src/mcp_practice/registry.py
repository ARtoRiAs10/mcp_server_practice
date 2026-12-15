"""Tool registry: builtins + extra variants + user plugins (practice anything).

Add your own MCP tool in 3 steps:
1. Create src/mcp_practice/plugins/my_tool.py with register(registry).
2. registry.add_tool(schema_dict, handler_fn) — handler takes args dict, returns JSON-able dict.
3. Restart the server; it appears in tools/list automatically. No server code changes.
"""
import importlib
import pkgutil

from . import plugins as _plugins_pkg
from .tools import TOOLS, call_tool
from .tools_extra import EXTRA_TOOLS, call_extra


def _bind(fn, name):
    def handler(args):
        return fn(name, args)
    return handler


class ToolRegistry:
    def __init__(self):
        self.schemas = {t["name"]: t for t in TOOLS + EXTRA_TOOLS}
        self.handlers = {}
        for tool in TOOLS:
            self.handlers[tool["name"]] = _bind(call_tool, tool["name"])
        for tool in EXTRA_TOOLS:
            self.handlers[tool["name"]] = _bind(call_extra, tool["name"])
        self.load_plugins()

    def add_tool(self, schema: dict, handler):
        name = schema["name"]
        if name in self.schemas:
            raise ValueError(f"duplicate tool name: {name}")
        self.schemas[name] = schema
        self.handlers[name] = handler

    def load_plugins(self):
        loaded = []
        for info in pkgutil.iter_modules(_plugins_pkg.__path__):
            if info.name == "__init__":
                continue
            mod = importlib.import_module(f"mcp_practice.plugins.{info.name}")
            if hasattr(mod, "register"):
                mod.register(self)
                loaded.append(info.name)
        return loaded

    def list_tools(self):
        return list(self.schemas.values())

    def call(self, name, args):
        if name not in self.handlers:
            raise KeyError(name)
        return self.handlers[name](args or {})
