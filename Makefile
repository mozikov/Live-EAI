.PHONY: help init up down build restart logs clean init-env init-db ps health langfuse-up langfuse-down langfuse-logs langfuse-ps langfuse-clean

help:
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Main commands:'
	@echo '  init          - Initialize environment, build, start services, and setup database'
	@echo '  up            - Start all services'
	@echo '  down          - Stop all services'
	@echo '  build         - Build all Docker images'
	@echo '  restart       - Restart all services'
	@echo '  logs          - View logs from all services'
	@echo '  logs-llm      - View LLM API logs'
	@echo '  logs-backend  - View backend logs'
	@echo '  ps            - Show running containers'
	@echo '  health        - Check health of all services'
	@echo '  clean         - Stop services and remove volumes'
	@echo ''
	@echo 'Database commands:'
	@echo '  init-db       - Initialize database (migrations + seed)'
	@echo '  db-refresh    - Reset and reinitialize database'
	@echo ''
	@echo 'LangFuse commands:'
	@echo '  langfuse-up    - Start LangFuse services'
	@echo '  langfuse-down  - Stop LangFuse services'
	@echo '  langfuse-logs  - View LangFuse logs'
	@echo '  langfuse-ps    - Show LangFuse containers status'
	@echo '  langfuse-clean - Stop LangFuse and remove volumes'

init-env:
	@echo "Creating environment files..."
	@if [ -f .env.example ]; then \
		test -f .env || cp .env.example .env && echo "  ✓ Created .env from .env.example"; \
	else \
		echo "  ⚠ .env.example not found in root (optional)"; \
	fi
	@if [ -f llm-framework/example.env ]; then \
		test -f llm-framework/.env || cp llm-framework/example.env llm-framework/.env && echo "  ✓ Created llm-framework/.env from example.env"; \
	else \
		echo "  ✗ llm-framework/example.env not found!"; \
	fi
	@if [ -f web-app/.env.example ]; then \
		test -f web-app/.env || cp web-app/.env.example web-app/.env && echo "  ✓ Created web-app/.env from .env.example"; \
	else \
		echo "  ✗ web-app/.env.example not found!"; \
	fi
	@echo ""
	@echo "Environment files created. Please edit them with your API keys and settings:"
	@echo "  - llm-framework/.env (OpenRouter API key, LangFuse settings)"
	@echo "  - web-app/.env (Database credentials, etc.)"

init: init-env build up init-db
	@echo ""
	@echo "========================================"
	@echo "Setup complete! Access the application:"
	@echo "  - Frontend: http://localhost"
	@echo "  - Backend API: http://localhost:8000"
	@echo "  - LLM API: http://localhost:8001"
	@echo ""
	@echo "Optional: Start LangFuse for LLM tracing:"
	@echo "  make langfuse-up"
	@echo "  Then access: http://localhost:3000"
	@echo "========================================"

build:
	set -a && . ./web-app/.env && set +a && docker compose build

up:
	set -a && . ./web-app/.env && set +a && docker compose up -d

down:
	set -a && . ./web-app/.env && set +a && docker compose down

restart: down up

logs:
	set -a && . ./web-app/.env && set +a && docker compose logs -f

logs-llm:
	set -a && . ./web-app/.env && set +a && docker compose logs -f llm-api

logs-backend:
	set -a && . ./web-app/.env && set +a && docker compose logs -f backend

ps:
	@docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

init-db:
	@echo "Waiting for database..."
	@until docker exec $$(docker ps --filter name=db --format "{{.Names}}" | head -1) pg_isready -U postgres -d app > /dev/null 2>&1; do sleep 1; done
	@echo "Running migrations..."
	@docker exec $$(docker ps --filter name=backend --format "{{.Names}}" | head -1) alembic upgrade head
	@echo "Seeding database..."
	@docker exec $$(docker ps --filter name=backend --format "{{.Names}}" | head -1) bash scripts/seed.sh
	@echo "Database initialized successfully!"

db-refresh:
	@docker exec $$(docker ps --filter name=backend --format "{{.Names}}" | head -1) bash scripts/purge-db.sh
	@$(MAKE) init-db

clean:
	set -a && . ./web-app/.env && set +a && docker compose down -v

clean-all: clean
	set -a && . ./web-app/.env && set +a && docker compose down -v --rmi all

health:
	@echo "Checking service health..."
	@curl -s http://localhost:8001/health > /dev/null && echo "✓ LLM API (http://localhost:8001): OK" || echo "✗ LLM API: FAIL"
	@curl -s http://localhost/ > /dev/null && echo "✓ Frontend (http://localhost): OK" || echo "✗ Frontend: FAIL"
	@docker exec $$(docker ps --filter name=backend --format "{{.Names}}" | head -1) curl -s http://llm-api:8000/health > /dev/null && echo "✓ Backend -> LLM API connection: OK" || echo "✗ Backend -> LLM API: FAIL"
	@curl -s http://localhost:3000/api/public/health > /dev/null && echo "✓ LangFuse (http://localhost:3000): OK" || echo "✗ LangFuse: FAIL (not started or starting)"

# LangFuse commands
langfuse-up:
	@echo "Starting LangFuse services..."
	@cd langfuse && docker compose up -d
	@echo "LangFuse is starting. UI will be available at http://localhost:3000"
	@echo "Wait ~30 seconds for services to be ready, then check: make langfuse-ps"

langfuse-down:
	@echo "Stopping LangFuse services..."
	@cd langfuse && docker compose down

langfuse-logs:
	@cd langfuse && docker compose logs -f

langfuse-ps:
	@echo "LangFuse containers status:"
	@cd langfuse && docker compose ps

langfuse-clean:
	@echo "Stopping LangFuse and removing volumes..."
	@cd langfuse && docker compose down -v
	@echo "LangFuse data has been removed."
