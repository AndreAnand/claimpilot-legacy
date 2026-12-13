.PHONY: install run seed reset docs test lint

install:        ## install with dev dependencies
	pip install -e '.[dev]'

run:            ## run the API on :8000 (SQLite, auto-seeded on first start)
	uvicorn legacy_claims.app:app --reload --port 8000

seed:           ## seed the database pointed to by DATABASE_URL
	python -m legacy_claims.seed

reset:          ## drop and reseed
	python -m legacy_claims.seed --reset

docs:           ## regenerate the customer's documents in customer-docs/
	python scripts/build_customer_docs.py

test:
	pytest -q

lint:
	ruff check .
