# Particular Audience Agentic Commerce MCP server.
# The image builds with no secrets and runs as a non-root user.
# Default transport is stdio (stdout is the MCP protocol stream).
#
# Demo, no credentials:
#   docker run -i --rm -e ATS_MCP_DEMO=1 particular-audience-agentic-commerce-mcp
# Live:
#   docker run -i --rm --env-file .env particular-audience-agentic-commerce-mcp
# SSE or streamable HTTP. The process binds 127.0.0.1 unless HOST=0.0.0.0.
#   docker run --rm -p 3000:3000 -e MCP_TRANSPORT=streamable-http -e HOST=0.0.0.0 -e ATS_MCP_DEMO=1 particular-audience-agentic-commerce-mcp
# Optional inbound bearer (stdio ignores it):
#   docker run --rm -p 3000:3000 -e MCP_TRANSPORT=sse -e HOST=0.0.0.0 -e MCP_INBOUND_BEARER_TOKEN=replace-me -e ATS_MCP_DEMO=1 particular-audience-agentic-commerce-mcp

FROM python:3.11-slim

LABEL org.opencontainers.image.source="https://github.com/Particular-Audience/particular-audience-agentic-commerce-mcp" \
      org.opencontainers.image.description="Particular Audience Agentic Commerce MCP server" \
      org.opencontainers.image.licenses="MIT" \
      io.modelcontextprotocol.server.name="io.github.Particular-Audience/particular-audience-agentic-commerce"

RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin mcp

WORKDIR /app

COPY pyproject.toml README.md LICENSE mcp_search_server.py price_beat.py ./

RUN pip install --no-cache-dir .

USER mcp

ENV MCP_TRANSPORT=stdio \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# stdio has no port. HTTP transports probe /healthz, which does not call the backend.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import os,sys,urllib.request; t=os.environ.get('MCP_TRANSPORT','stdio').strip().lower(); sys.exit(0) if t in ('','stdio') else urllib.request.urlopen('http://127.0.0.1:%s/healthz' % os.environ.get('PORT','3000'), timeout=3)"

ENTRYPOINT ["particular-audience-agentic-commerce-mcp"]
