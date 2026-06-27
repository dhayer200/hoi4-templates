.PHONY: all data data-all paper cookbook test lint pre-ship feature setup-hooks web-install web-dev web-build clean

HOI4_INSTALL ?= /Users/mbp/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV

PYTHON ?= .venv/bin/python

all: data-all paper cookbook web-build

data:
	HOI4_INSTALL="$(HOI4_INSTALL)" $(PYTHON) -m hoi4_templates.cli optimize-land --progress

data-all:
	HOI4_INSTALL="$(HOI4_INSTALL)" $(PYTHON) -m hoi4_templates.cli optimize-all --progress

paper: paper/main.typ data/derived/land_matrix.json
	typst compile --root . paper/main.typ paper/paper.pdf

cookbook: cookbook/main.typ data/derived/land_matrix.json
	typst compile --root . cookbook/main.typ cookbook/cookbook.pdf

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check src tests
	$(PYTHON) -m mypy

pre-ship:
	@bash scripts/pre-ship.sh

feature:
	@bash scripts/new-feature.sh $(HOI4)

setup-hooks:
	@bash scripts/install-git-hooks.sh

web-install:
	cd web && npm install

web-dev: web-install
	cd web && npm run dev

web-build: web-install
	cd web && npm run build

clean:
	rm -f paper/paper.pdf cookbook/cookbook.pdf
	rm -rf web/dist
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache build dist *.egg-info
