.PHONY: install up down migrate migration format lint typecheck test check

install:
	uv sync --locked

# Creates .env from the template on a clean clone; an existing .env is left alone.
.env:
	cp .env.example .env

up: .env
	docker compose up -d --wait
	$(MAKE) migrate

down:
	docker compose down

migrate:
	uv run alembic upgrade head

# Usage: make migration m="Add launch fields to campaigns"
# Numbers revisions 0001, 0002, ... so files sort in order. Review the script before committing.
NEXT_REV = $(shell printf '%04d' $$(( $$(ls migrations/versions/[0-9]*.py | wc -l) + 1 )))
migration:
	@test -n "$(m)" || (echo 'usage: make migration m="Describe the change"' && exit 1)
	uv run alembic revision --autogenerate --rev-id $(NEXT_REV) -m "$(m)"

format:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff format --check .
	uv run ruff check .

typecheck:
	uv run mypy src tests migrations

test:
	uv run pytest

check: lint typecheck test
