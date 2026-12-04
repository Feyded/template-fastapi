
FROM python:3.14-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

# Copy dependency files first for Docker layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies without installing the application
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source
COPY . .

# Install the application
RUN uv sync --frozen --no-dev

# Start FastAPI using Uvicorn
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
