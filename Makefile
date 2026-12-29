.DEFAULT_GOAL := help
.PHONY: help setup inspect format lint types scan test check

help: ## List the targets
	@awk 'BEGIN {FS = ":.*## "} /^[a-z0-9_-]+:.*## / {printf "  %-8s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Install the locked packages
	uv sync --locked

inspect: ## Open the MCP Inspector and call the tools by hand (needs Node.js)
	uv run --locked mcp dev featurestore_server.py

format: ## Sort imports, apply safe fixes, format
	uv run --locked ruff check --fix .
	uv run --locked ruff format .

lint: ## Ruff
	uv run --locked ruff check .
	uv run --locked ruff format --check .

types: ## Pyrefly
	uv run --locked pyrefly check

scan: ## Skylos: secrets, security findings, vulnerable dependencies
	SKYLOS_NO_TELEMETRY=1 uv run --locked --with skylos==5.13.0 skylos . -a --gate --no-upload --no-clipboard --format concise

test: ## Call every tool through an in-memory client
	uv run --locked pytest -q

check: lint types scan test ## Everything above; run it before a commit
