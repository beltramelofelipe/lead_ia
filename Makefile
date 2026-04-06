.PHONY: install dev run test lint docker-up docker-down clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

run:
	uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

test:
	pytest tests/ -v --tb=short

lint:
	ruff check src/ tests/

lint-fix:
	ruff check src/ tests/ --fix

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache dist build
