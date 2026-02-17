ifneq ("$(wildcard .env)","")
    include .env
else
    $(error ".env file is missing! Run 'cp .env.example .env' to create it")
endif

up: docker-up
down: docker-down
restart: down up

init: docker-down docker-pull docker-build docker-up backend-init
backend-init: wait-db migrate seed

docker-up:
	docker compose up -d
docker-down:
	docker compose down --remove-orphans
docker-clear-volumes:
	docker compose down --remove-orphans -v
docker-pull:
	docker compose pull
docker-build:
	docker compose build

wait-db:
	until docker compose exec -T db pg_isready --timeout=0 --dbname=app ; do sleep 1; done
create-test-db:
	docker compose exec -T db psql -U '${POSTGRES_USER}' '${POSTGRES_DB}' -tc "SELECT 1 FROM pg_database WHERE datname = '${POSTGRES_TEST_DB}'" | grep -q 1 || \
	docker compose exec -T db psql -U '${POSTGRES_USER}' '${POSTGRES_DB}' -c "CREATE DATABASE ${POSTGRES_TEST_DB}"
run-test:
	docker compose exec backend bash /app/scripts/test.sh
test: wait-db create-test-db run-test

migrate:
	docker compose exec backend alembic upgrade head
seed:
	docker compose exec backend bash /app/scripts/seed.sh
seed-with-fake-data:
	docker compose exec backend bash /app/scripts/seed.sh --seed
purge-db:
	docker compose exec backend bash /app/scripts/purge-db.sh
db-refresh: purge-db migrate seed

lint:
	docker compose exec backend bash /app/scripts/lint.sh
lint-fix:
	docker compose exec backend bash /app/scripts/format.sh
	