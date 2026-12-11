# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim AS builder

WORKDIR /app

# Enable bytecode compilation for faster startup
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install dependencies into a venv
# In workspace: root package (reference-rag) includes all extras via reference-rag-slim
# Copy workspace member directories first (needed for workspace resolution)
COPY pyproject.toml uv.lock ./
COPY reference_rag_slim/pyproject.toml reference_rag_slim/README.md reference_rag_slim/LICENSE reference_rag_slim/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev --extra ingester

# Install the project itself (with the ingester extra so reference-rag-ingester is on PATH)
COPY reference_rag_slim reference_rag_slim/
COPY README.md LICENSE ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-editable --no-dev --extra ingester \
        --reinstall-package reference-rag --reinstall-package reference-rag-slim

# Final layer
FROM python:3.13-slim-trixie
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

# Data volume mount point, used when reference-rag.yaml sets storage.data_dir: /data
RUN mkdir -p /data

ENV PATH="/app/.venv/bin:$PATH"

# Expose MCP server (8001) and ingester control plane (8765) ports.
# docker-compose overrides this image's default command to run either the
# MCP server (read-only) or the ingester service.
EXPOSE 8001 8765

# Default command: read-only MCP server. The companion ingester service is
# launched via docker-compose against the same image.
CMD ["reference-rag", "--config", "/app/reference-rag.yaml", "mcp", "--host", "0.0.0.0", "--port", "8001"]
