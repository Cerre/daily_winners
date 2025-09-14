.PHONY: help install test test-verbose test-caching test-calculator run run-cached run-debug run-cached-debug clean

# Default target
help:
	@echo "Available commands:"
	@echo "  install           - Install dependencies"
	@echo "  test              - Run all tests"
	@echo "  run               - Run the API server (no caching)"
	@echo "  run-cached        - Run the API server with caching enabled"
	@echo "  run-debug         - Run the API server in debug mode"
	@echo "  run-cached-debug  - Run with both caching and debug enabled"
	@echo "  clean             - Clean up cache files"

# Installation
install:
	uv sync

# Testing commands
test:
	uv run python -m pytest -v -s

# Running the application
run:
	uv run python -m src.main --file-path test_data/sample_data.csv

run-cached:
	uv run python -m src.main --file-path test_data/sample_data.csv --enable-caching

run-debug:
	uv run python -m src.main --file-path test_data/sample_data.csv --log-level DEBUG

run-cached-debug:
	uv run python -m src.main --file-path test_data/sample_data.csv --enable-caching --log-level DEBUG

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache/