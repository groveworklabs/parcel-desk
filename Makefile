# Parcel Desk is two uv projects: the repository root (contract and fixture
# tooling) and app/ (the application). `make setup` prepares both.

# bash for pipefail in `audit`; set there, not in .SHELLFLAGS, which the
# GNU make 3.81 that macOS ships ignores.
SHELL := bash

AUDIT := uv run pip-audit --require-hashes --disable-pip --progress-spinner off -r /dev/stdin

.PHONY: setup lint format test build audit fixture-gate

setup:
	uv sync --locked
	uv sync --locked --directory app

lint:
	uv lock --check
	uv lock --check --directory app
	uv run ruff format --check
	uv run ruff check
	uv run mypy

format:
	uv run ruff format
	uv run ruff check --fix

test:
	uv run pytest
	uv run --directory app pytest

build:
	uv build --directory app

# pipefail, so a stale lock that stops `uv export` cannot pass as a clean audit.
audit:
	set -o pipefail; uv export --locked --all-groups --no-emit-project | $(AUDIT)
	set -o pipefail; uv export --locked --all-groups --no-emit-project --directory app | $(AUDIT)

# Each nickname check fails at the base and passes with the reference patch.
fixture-gate:
	uv run python fixtures/nickname/gate.py
