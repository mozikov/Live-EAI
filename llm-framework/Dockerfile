FROM mirror.gcr.io/library/python:3.11-slim

WORKDIR /app

# Install system dependencies including curl for healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install --upgrade pip && \
    pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry config installer.max-workers 10

# Copy project files
COPY pyproject.toml poetry.lock* ./
COPY . .

# Install dependencies (with server group for FastAPI)
RUN poetry install --with server --no-interaction --no-ansi

# Set permissions
RUN chmod -R 775 /app

# Expose port
EXPOSE 8000

# Run the API server
CMD ["poetry", "run", "run-app"]
