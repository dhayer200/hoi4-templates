.PHONY: all data paper cookbook test lint clean

all: paper cookbook

data:
	python -m hoi4_templates.cli optimize-land

paper: paper/main.typ
	typst compile paper/main.typ paper/paper.pdf

cookbook: cookbook/main.typ
	typst compile cookbook/main.typ cookbook/cookbook.pdf

test:
	pytest

lint:
	ruff check src tests
	mypy

clean:
	rm -f paper/paper.pdf cookbook/cookbook.pdf
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache build dist *.egg-info
