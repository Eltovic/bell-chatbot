.PHONY: help install install-dev run test clean format lint

help:
	@echo "Available commands:"
	@echo "  make install          Install dependencies"
	@echo "  make install-dev      Install dev dependencies"
	@echo "  make run              Run the development server"
	@echo "  make test             Run tests"
	@echo "  make test-verbose     Run tests with verbose output"
	@echo "  make clean            Clean up cache files"
	@echo "  make format           Format code with black"
	@echo "  make lint             Lint code with flake8"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

run:
	python -m uvicorn app.main:app --reload

test:
	pytest

test-verbose:
	pytest -v -s

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type f -name .DS_Store -delete
	rm -rf .venv

format:
	black app/ tests/

lint:
	flake8 app/ tests/ --max-line-length=120
