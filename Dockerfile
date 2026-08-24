# Standalone ViromeChat MCP data server (server_mcp.py) — owns the taxonomy CSV
# and the S3 host Parquet dataset (via DuckDB), exposes them as MCP tools/
# resources over HTTP. Build from the repo root: docker build -t viromeatlas-mcp .

FROM python:3.11-slim

WORKDIR /app

# Install Python deps first for better layer caching.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Non-root user with a real, writable HOME: "adduser --system" alone gives
# HOME=/nonexistent, and DuckDB needs a writable HOME to install/load the
# httpfs extension (otherwise: "IO Error: Can't find the home directory").
RUN addgroup --gid 1000 app \
    && adduser --uid 1000 --gid 1000 --system --home /home/app --shell /usr/sbin/nologin app \
    && mkdir -p /home/app && chown app:app /home/app
ENV HOME=/home/app

COPY --chown=app:app mcp_config.py server_mcp.py ./
# ./data (TAXONOMY.csv + column descriptors) is baked in at build time; the
# S3 Parquet dataset is queried remotely, never copied.
COPY --chown=app:app data/ ./data/

EXPOSE 8000

USER app

CMD ["python", "server_mcp.py"]
