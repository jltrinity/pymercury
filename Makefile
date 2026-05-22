.DEFAULT_GOAL := help

PYTHON ?= python3
VENV ?= .venv
PIP := $(VENV)/bin/pip
UVICORN := $(VENV)/bin/uvicorn
PYTEST := $(VENV)/bin/pytest
PIP_COMPILE := $(VENV)/bin/pip-compile
ENCODE_PASSWORD := $(PYTHON) scripts/encode_password.py
PIP_CACHE_DIR := .cache/pip
PIP_TOOLS_CACHE_DIR := .cache/pip-tools

.PHONY: help venv install requirements run dev test encode-password db-reset lint format clean

help:
	@echo "Available commands:"
	@echo "  make venv          Create the virtual environment"
	@echo "  make install       Install dependencies from requirements.txt"
	@echo "  make requirements  Compile requirements.in -> requirements.txt with pip-compile"
	@echo "  make run           Run the app at http://127.0.0.1:8000"
	@echo "  make dev           Run the app with reload enabled"
	@echo "  make test          Run the pytest suite"
	@echo "  make encode-password PASSWORD=secret  Generate ADMIN_PASSWORD_HASH"
	@echo "  make db-reset      Remove the local SQLite database"
	@echo "  make clean         Clean caches"

venv:
	$(PYTHON) -m venv $(VENV)
	mkdir -p $(PIP_CACHE_DIR) $(PIP_TOOLS_CACHE_DIR)
	PIP_CACHE_DIR=$(PIP_CACHE_DIR) $(PIP) install --upgrade pip pip-tools

install: venv
	$(PIP) install -r requirements.txt

requirements: venv
	PIP_TOOLS_CACHE_DIR=$(PIP_TOOLS_CACHE_DIR) $(PIP_COMPILE) requirements.in --output-file requirements.txt

run:
	$(UVICORN) app.main:app --host 127.0.0.1 --port 8000

dev:
	$(UVICORN) app.main:app --host 127.0.0.1 --port 8000 --reload

test:
	$(PYTEST)

encode-password:
	@if [ -n "$(PASSWORD)" ]; then \
		$(ENCODE_PASSWORD) "$(PASSWORD)"; \
	else \
		$(ENCODE_PASSWORD); \
	fi

db-reset:
	rm -f data/app.db

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" -o -name "*.pyd" \) -delete
