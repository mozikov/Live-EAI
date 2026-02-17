FROM tiangolo/uvicorn-gunicorn-fastapi:python3.10

WORKDIR /app/

# Install Poetry using pip (more reliable in Docker)
RUN pip install --no-cache-dir poetry

ENV PYTHONPATH=/app

# Copy poetry.lock* in case it doesn't exist in the repo
COPY ./pyproject.toml ./poetry.lock* /app/

# Configure and install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-root

COPY ./scripts /app/scripts

COPY ./alembic.ini /app/

COPY ./app /app/app
