.PHONY: install dev test test-unit test-integration lint format format-check type-check check clean pre-commit

install:
	uv sync --all-extras

dev:
	uv run uvicorn kip.integrations.fastapi.app:app --reload --port 8001

test:
	uv run pytest

test-unit:
	uv run pytest tests/unit/

test-integration:
	uv run pytest tests/integration/

lint:
	uv run ruff check src/ tests/ examples/

format:
	uv run ruff format src/ tests/ examples/

format-check:
	uv run ruff format --check src/ tests/ examples/

type-check:
	uv run mypy src/kip/

check: lint format-check type-check test

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +
	rm -rf dist/ build/ *.egg-info coverage.xml .coverage htmlcov/

pre-commit:
	uv run pre-commit install
	uv run pre-commit run --all-files
