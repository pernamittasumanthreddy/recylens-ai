.PHONY: train migrate seed test test-frontend build lint audit-apis verify loc

train:
	python scripts/train_all_models.py

migrate:
	python backend/manage.py migrate

seed:
	python scripts/seed_database.py

test:
	python -m pytest tests -v

test-frontend:
	npm --prefix frontend test

build:
	npm --prefix frontend run build

lint:
	ruff check backend ml_engine scripts tests

audit-apis:
	python scripts/audit_zero_external_apis.py

verify:
	python scripts/verify_system.py

loc:
	python scripts/loc_metrics.py
