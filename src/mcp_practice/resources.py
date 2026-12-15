"""MCP resources + prompts (the other two MCP primitives besides tools)."""

RESOURCES = [
    {"uri": "practice://info", "name": "Server info", "mimeType": "application/json",
     "description": "Name, version and tool count of this practice server."},
    {"uri": "practice://tools-catalog", "name": "Tools catalog", "mimeType": "text/markdown",
     "description": "Markdown list of every registered tool (builtins + variants + plugins)."},
]

PROMPTS = [
    {"name": "explain_for_beginner", "description": "Explain a concept simply, with an example.",
     "arguments": [{"name": "topic", "description": "Topic to explain", "required": True}]},
    {"name": "summarize_text", "description": "Summarize the given text in three bullets.",
     "arguments": [{"name": "text", "description": "Text to summarize", "required": True}]},
]


def read_resource(uri: str, registry) -> dict:
    if uri == "practice://info":
        from . import PROTOCOL_VERSION, SERVER_NAME, __version__
        return {"contents": [{"uri": uri, "mimeType": "application/json",
                              "text": __import__("json").dumps(
                                  {"name": SERVER_NAME, "version": __version__,
                                   "protocolVersion": PROTOCOL_VERSION,
                                   "tool_count": len(registry.list_tools())})}] }
    if uri == "practice://tools-catalog":
        lines = ["# Tools catalog", ""]
        for t in sorted(registry.list_tools(), key=lambda x: x["name"]):
            lines.append(f"- **{t['name']}** — {t['description']}")
        return {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": "\n".join(lines)}]}
    raise KeyError(uri)


def get_prompt(name: str, arguments: dict) -> dict:
    arguments = arguments or {}
    if name == "explain_for_beginner":
        topic = arguments.get("topic", "")
        if not topic: raise ValueError("topic is required")
        text = (f"Explain {topic} to a beginner: one-sentence definition first, then a "
                "concrete example, then one common pitfall. Keep it under 150 words.")
    elif name == "summarize_text":
        text_arg = arguments.get("text", "")
        if not text_arg: raise ValueError("text is required")
        text = f"Summarize this text in exactly three bullet points:\n\n{text_arg[:5000]}"
    else:
        raise KeyError(name)
    return {"description": name, "messages": [{"role": "user", "content": {"type": "text", "text": text}}]}
