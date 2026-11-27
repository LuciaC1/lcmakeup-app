.PHONY: run test migrate-up migrate-down lint dev

-include backend/.env
export

DATABASE_URL ?= postgresql+psycopg://glamtracker:glamtracker_dev@localhost:5433/glamtracker

## run: Ejecuta el servidor FastAPI en local
run:
	cd backend && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

## test: Ejecuta pytest en el backend y build de verificación en el frontend
test:
	cd backend && uv run pytest
	cd frontend && npm run build

## migrate-up: Aplica todas las migraciones pendientes con Alembic
migrate-up:
	cd backend && uv run alembic upgrade head

## migrate-down: Revierte la última migración aplicada con Alembic
migrate-down:
	cd backend && uv run alembic downgrade -1

## lint: Ejecuta ruff (check + format check) en el backend y lint en el frontend
lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint

## dev: Levanta PostgreSQL + backend con Docker y el servidor de desarrollo del frontend
dev:
	docker compose up -d --build postgres backend
	cd frontend && npm run dev
