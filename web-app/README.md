## Game Theory service.

Stack:
🐍 Python3.11
🐍 FastAPI
🐍 SQLAlchemy2
🐍 Pydantic2
🐍 Pytest
🏷️ Postgres
🏷️ Redis

## Installation
Follow these steps to get your development environment up and running:
1. **Generate ssh key and add it to gitlab profile:**
  ```bash
  ssh-keygen -t ed25519
  ```
2. **Clone the repository:**
  ```bash
  git clone git@gitlab.2a2i.org:industrial-ai/gametheory-emotions.git my-app
  cd my-app
  ```
3. **Create a .env file** by copying the example:
  ```bash
  cp .env.example .env
  ```
4. **Initialize the project** by running:
  ```bash
  make init
  ```
5. **Health check:**
  ```bash
  curl localhost/api/test
  ```

## The application is organized into the following directories:

- **Factories**: Factory classes for creating instances with randomized data using Faker.
- **Migrations**: Alembic migrations for database schema changes.
- **Models**: SQLModel definitions for database interactions.
- **Repositories**: Classes for interacting with the database.
- **Router**: Routing definitions for API endpoints.
- **Seeders**: Scripts for seeding the database with initial data.
- **Services**: Business logic components of the application.
- **Tests**: Unit and integration tests for the application.

## Makefile Commands

Here are the commands defined in the `Makefile` to simplify development tasks:

- **docker-up**: Start the Docker containers.
  ```bash
  make docker-up
- **docker-down**: Stop the Docker containers.
  ```bash
  make docker-down
- **test**: Run the test suite.
  ```bash
  make test
- **migrate**: Apply database migrations.
  ```bash
  make migrate
- **seed**: Populate the database with initial data.
  ```bash
  make seed
- **seed-with-fake-data**: Populate the database with initial and test data.
  ```bash
  make seed-with-fake-data
- **lint**: Run static analysis tools mypy and ruff.
  ```bash
  make lint
- **lint-fix**: Run ruff and automatically fix issues.
  ```bash
  make lint-fix

## Additional Information
- **Configuration**: Modify the `.env` file to configure the environment variables as needed.
- **Documentation**: The API documentation is available at `/api/docs` when the application is running.

## Show logs
```bash
docker logs prisoner_dilemma_backend --tail 100 -f 
docker logs prisoner_dilemma_frontend --tail 100 -f
docker logs prisoner_dilemma_db --tail 100 -f
docker logs prisoner_dilemma_nginx --tail 100 -f
docker logs prisoner_dilemma_redis --tail 100 -f
```

## Debug query
```bash
print(str(stmt.compile(compile_kwargs={'literal_binds': True})))
```