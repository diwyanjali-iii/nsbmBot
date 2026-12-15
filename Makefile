.PHONY: test test-unit test-contract test-integration test-evals lint typecheck up down ingest

test:
	pytest

test-unit:
	pytest tests/unit -m unit

test-contract:
	pytest tests/contract -m contract

test-integration:
	pytest tests/integration -m integration

test-evals:
	python -m evals.runner

lint:
	ruff check .

typecheck:
	mypy shared services

up:
	docker compose --profile dev up -d --build

down:
	docker compose --profile dev down

ingest:
	python -m services.ingest.main --manifest corpus/manifest.yaml --docs-dir corpus/docs
