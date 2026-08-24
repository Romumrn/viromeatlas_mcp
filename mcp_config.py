"""
mcp_config.py — Non-secret configuration for the ViromeChat MCP server.

This file used to be a slice of the monorepo's shared `config.py`; the MCP
server is now a standalone service and only needs these few values. Secrets
(S3 credentials) are NOT stored here — they live in a gitignored `.env` file
loaded at import time by `server_mcp.py` via `load_env_file()`. See
`.env.example` for the expected keys.
"""

import os

# ==================== PATHS ==================== #
# TAXONOMY.csv is loaded fully into memory as df_taxo at startup. Relative to
# the process working directory (the repo root when run with `python
# server_mcp.py`, or /app inside the Docker image).
TAXO_DB_PATH = os.environ.get("TAXO_DB_PATH", "data/TAXONOMY.csv")

# .env file holding the S3 credentials, loaded into os.environ at import time.
MCP_ENV_PATH = os.environ.get("MCP_ENV_PATH", ".env")


# ==================== TOOL DEFAULTS ==================== #
# UI-configurable defaults. The client applies the matching expert setting to
# any tool whose JSON schema declares a parameter with one of these names, so
# the values here are only the fallbacks used when the client sends nothing.
DEFAULT_PREVIEW_ROWS    = 50
DEFAULT_WIKIPEDIA_LIMIT = 4000


def load_env_file(env_path: str) -> None:
    """
    Load KEY=VALUE pairs from a .env-style file into os.environ, without
    overriding variables already set in the real environment (so a real
    deployment's env vars always win over a local .env file).
    """
    if not os.path.exists(env_path):
        return
    with open(env_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if key and key not in os.environ:
                os.environ[key] = value.strip()
