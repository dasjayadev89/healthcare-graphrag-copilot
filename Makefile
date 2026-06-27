.PHONY: setup demo test lint clean

setup:
	python -m venv .venv
	. .venv/bin/activate && pip install -U pip && pip install -e ".[dev]"

demo:
	python -m healthcare_graphrag.demo

test:
	pytest -q

lint:
	ruff check src tests

clean:
	rm -rf .pytest_cache .ruff_cache dist build *.egg-info data/runtime
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

