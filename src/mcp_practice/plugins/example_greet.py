"""EXAMPLE plugin — copy this file with your own tools to practice adding MCP tools.

Contract: define register(registry) where registry.add_tool(schema, handler).
The server loads every plugin module automatically (see registry.py).
"""


def register(registry):
    registry.add_tool(
        {"name": "greet", "description": "Greet someone by name (example plugin tool).",
         "inputSchema": {"type": "object",
                         "properties": {"name": {"type": "string", "maxLength": 100}},
                         "required": ["name"]}},
        lambda args: {"message": f"Hello, {args['name']}! (from example_greet plugin)"},
    )
