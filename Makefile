.PHONY: install up down format lint typecheck test check

install:
	uv sync --locked

# Creates .env from the template on a clean clone; an existing .env is left alone.
.env:
	cp .env.example .env

up: .env
	docker compose up -d --wait

down:
	docker compose down

format:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff format --check .
	uv run ruff check .

typecheck:
	uv run mypy src tests

test:
	uv run pytest

check: lint typecheck test
