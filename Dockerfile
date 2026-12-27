FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml README.md /app/
COPY src/ /app/src/
RUN pip install --no-cache-dir -e . \
    && useradd --uid 10000 --create-home --home-dir /data --shell /usr/sbin/nologin appuser \
    && mkdir -p /data \
    && chown -R 10000:10000 /app /data

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV MCP_TRANSPORT=http
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8000
ENV HOME=/data

USER 10000:10000
EXPOSE 8000
ENTRYPOINT ["nojutsu-mcp", "serve", "--http", "--host", "0.0.0.0", "--port", "8000"]
