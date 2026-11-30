.DEFAULT_GOAL := help
.PHONY: help up down logs setup lint typecheck test e2e check fmt migrate

help: ## Show available commands
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

up: ## Start the full stack (docker compose)
	docker compose up --build

down: ## Stop the stack
	docker compose down

logs: ## Tail api + worker logs
	docker compose logs -f api worker

setup: ## Install local toolchains and git hooks
	cd backend && uv sync
	cd frontend && npm ci
	pre-commit install

lint: ## Lint backend + frontend
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint && npm run format:check

typecheck: ## mypy + tsc
	cd backend && uv run mypy app tests
	cd frontend && npm run typecheck

test: ## Backend unit tests (no infra needed)
	cd backend && uv run pytest -m "not integration" --cov

e2e: ## Playwright end-to-end tests
	cd frontend && npm run test:e2e

check: lint typecheck test ## Everything CI runs, minus Docker

fmt: ## Auto-format everything
	cd backend && uv run ruff check . --fix && uv run ruff format .
	cd frontend && npm run format

migrate: ## Apply DB migrations inside the running api container
	docker compose exec api alembic upgrade head
