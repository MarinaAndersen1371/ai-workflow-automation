
# Stage 1: Build the Python environment
FROM python:3.14-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy dependency definitions first for better layer caching
COPY pyproject.toml uv.lock README.md ./

# Install production dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source
COPY src/ ./src/

# Install the project itself
RUN uv sync --frozen --no-dev


# Stage 2: Create the runtime image
FROM python:3.14-slim AS runtime

WORKDIR /app

# Copy the installed environment and application
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src

# Use the virtual environment by default
ENV PATH="/app/.venv/bin:$PATH"

# Expose the FastAPI port
EXPOSE 8000

# Start the API server
CMD ["uvicorn", "ai_workflow_automation.api:app", "--host", "0.0.0.0", "--port", "8000"]
