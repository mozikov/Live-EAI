# Live-EAI Framework

Research framework for studying human-LLM interactions in game theory experiments with emotional prompting capabilities.

## Project Structure

- **`llm-framework/`** - Game logic and LLM agent API (FastAPI service on port 8001)
- **`web-app/`** - Full-stack web application (FastAPI backend, PostgreSQL, Redis, Frontend)
- **`langfuse/`** - LangFuse deployment for LLM observability (optional, runs on port 3000)

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenRouter API key

### 1. Initialize Environment

```bash
make init-env
```

This automatically creates all `.env` files from templates:
- `.env` (root) - Basic Docker Compose settings
- `llm-framework/.env` - LLM API and LangFuse configuration
- `web-app/.env` - Web application and database settings

### 2. Configure API Keys and Settings

After running `make init-env`, edit the generated `.env` files:

**`llm-framework/.env`** - Add your OpenRouter API key:
```env
OPENROUTER_API_KEY=sk-or-your-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

**`web-app/.env`** - Set credentials (optional, defaults work for local dev):
```env
POSTGRES_PASSWORD=your_secure_password
SECRET_KEY=your_secret_key_here
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin_password

# Set to True to use LLM agent even in local/staging environment
USE_LLM_AGENT=True # True or False

# LLM Model Configuration
LLM_MODEL_PROVIDER=openrouter # Openrouter is the only option
LLM_MODEL_NAME=openai/gpt-4o-mini # Use only proprietary models
LLM_EMOTION_REASON=simple # Emotion reason for prompt
```

### 3. (Optional) Setup LangFuse for LLM Tracing

LangFuse provides observability for LLM calls. To enable it:

1. Start LangFuse:
   ```bash
   make langfuse-up
   ```

2. Open http://localhost:3000 and create an account/project

3. Get API keys from Settings → API Keys

4. Add to `llm-framework/.env`:
   ```env
   LANGFUSE_ENABLED=true
   LANGFUSE_PUBLIC_KEY=pk-lf-your-key-here
   LANGFUSE_SECRET_KEY=sk-lf-your-key-here
   ```

   **Note:** When using the root `docker-compose.yml`, `LANGFUSE_HOST` is automatically configured to `http://langfuse_server:3000` and `llm-api` is connected to LangFuse network. You only need to set `LANGFUSE_ENABLED=true` and API keys. If running `llm-framework` separately, you'll need to set `LANGFUSE_HOST=http://langfuse_server:3000` in `.env`.

See [langfuse/README.md](langfuse/README.md) for detailed instructions.

### 4. Launch Application

```bash
make init
```

This builds images, starts services, and initializes the database.

### 5. Access

- **Web Interface**: http://localhost
- **Backend API Docs**: http://localhost:8000/docs
- **LLM API Docs**: http://localhost:8001/docs
- **LangFuse UI**: http://localhost:3000 (if enabled)

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│           Docker Network (hl-eai-network)               │
│                                                         │
│  nginx:80 → backend:8000 → llm-api:8001                │
│               ↓                                         │
│          postgres:5432                                  │
│          redis:6379                                     │
│          frontend:5173                                  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│           LangFuse Network (langfuse-network)          │
│                                                         │
│  langfuse:3000 → postgres:5432                         │
│               ↓                                         │
│          clickhouse:8123                                │
└─────────────────────────────────────────────────────────┘
```

- **backend** communicates with **llm-api** using `http://llm-api:8000` (internal Docker network)
- External access to **llm-api** is via `http://localhost:8001`
- All main services share the `hl-eai-network` Docker network
- **LangFuse** runs in a separate network (`langfuse-network`) and can be started independently
- **llm-api** is connected to both networks and sends tracing data to LangFuse via `http://langfuse_server:3000` (when enabled)
- The root `docker-compose.yml` automatically configures `LANGFUSE_HOST=http://langfuse_server:3000` for `llm-api`

## Useful Commands

### Main Commands

```bash
make help          # Show all available commands
make init          # Full setup (env, build, start, db init)
make up            # Start all services
make down          # Stop all services
make build         # Rebuild Docker images
make restart       # Restart all services
make ps            # Check service status
make health        # Check health of services
make clean         # Stop and remove volumes
```

### Logs

```bash
make logs          # View all logs
make logs-llm      # View LLM API logs
make logs-backend  # View backend logs
```

### Database

```bash
make init-db       # Initialize database (migrations + seed)
make db-refresh    # Reset and reinitialize database
```

### LangFuse

```bash
make langfuse-up    # Start LangFuse services
make langfuse-down   # Stop LangFuse services
make langfuse-logs   # View LangFuse logs
make langfuse-ps     # Check LangFuse container status
make langfuse-clean  # Stop LangFuse and remove volumes
```

## Ports

| Service   | Internal | External | Description          |
|-----------|----------|----------|----------------------|
| nginx     | 80       | 80       | Web entry point      |
| backend   | 80       | 8000     | FastAPI backend      |
| frontend  | 5173     | 5173     | Vite dev server      |
| llm-api   | 8000     | 8001     | LLM Framework API    |
| postgres  | 5432     | 5432     | PostgreSQL database  |
| redis     | 6379     | 6379     | Redis cache          |
| langfuse  | 3000     | 3000     | LangFuse UI & API    |
| langfuse-postgres | 5432 | 5433 | LangFuse PostgreSQL |
| langfuse-clickhouse | 8123/9000 | 8123/9000 | LangFuse ClickHouse |

## Testing

### Test LLM API Connection

```bash
# From host
curl http://localhost:8001/health

# From backend container
docker exec -it prisoner_dilemma_backend curl http://llm-api:8000/health
```

### Check All Services

```bash
make health
```

## Troubleshooting

### Port Conflicts

If ports 80, 8000, 8001, 5173, 5432, 6379, 3000, 5433, 8123, or 9000 are in use:

```bash
# Check what's using the port
sudo lsof -i :8000

# Stop the conflicting service or change port mappings in docker-compose.yml
```

Note: LangFuse uses ports 3000, 5433, 8123, and 9000. If these conflict, edit `langfuse/docker-compose.yml`.

### Backend Can't Reach LLM API

1. Verify `AGENT_OPENAI_URL=http://llm-api:8000` in `web-app/.env`
2. Check both services are running: `make ps`
3. Test connection: `docker exec -it prisoner_dilemma_backend curl http://llm-api:8000/health`
4. Restart services: `make restart`

### LLM API Returns Errors

1. Check API key in `llm-framework/.env`
2. View logs: `make logs-llm`
3. Verify API key has credit/quota

### LangFuse Not Working

1. Ensure LangFuse is running: `make langfuse-ps`
2. Check LangFuse logs: `make langfuse-logs`
3. Verify API keys in `llm-framework/.env` are correct
4. Ensure `LANGFUSE_ENABLED=true` in `llm-framework/.env`
5. Check LangFuse UI is accessible: http://localhost:3000

### Database Connection Issues

```bash
# Reset database
make db-refresh
```

## Running Services Separately

You can run services independently if needed:

```bash
# LLM Framework only
cd llm-framework
docker compose up -d

# Web App only
cd web-app
make init

# LangFuse only
make langfuse-up
# or
cd langfuse
docker compose up -d
```

However, for production use, running via the root `docker-compose.yml` is recommended.

## Project Details

### LLM Framework

- Game theory games (Prisoner's Dilemma, Ultimatum Game, Public Goods Game, etc.)
- LLM agents with emotional prompting support
- OpenRouter API support (access to GPT, Claude, and other models)
- FastAPI service for game action processing
- **LangFuse integration** for LLM call tracing and observability (optional)

### Web Application

- FastAPI backend with PostgreSQL database
- User authentication and session management
- Real-time gameplay via WebSockets
- Experiment data collection
- Admin interface

## Development

### Database Migrations

```bash
make init-db       # Initialize database
make db-refresh    # Reset and reinitialize
```

### Viewing Logs

```bash
make logs          # All services
make logs-llm      # LLM API only
make logs-backend  # Backend only
```

### Rebuilding

```bash
make build         # Rebuild all images
make restart       # Restart all services
```
