FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .
RUN useradd -m app
USER app
# MCP stdio servers have no listening port: the host/client spawns the process and speaks JSON-RPC on stdin/stdout.
ENTRYPOINT ["python", "-m", "mcp_practice.server"]
