.DEFAULT_GOAL := help

# Every Python version which the package supports.
PYTHONS := 3.8 3.9 3.10 3.11 3.12 3.13 3.14 3.15

.PHONY: help install install-test install-latest lint format typecheck test test-all \
	coverage check docs docs-live docs-clean version build check-release check-line-endings check-contents publish \
	report-failure clean

help:  ## Show the available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "} {printf "  %-18s %s\n", $$1, $$2}'

install:  ## Create the virtual environment and install all dependencies
	uv sync --locked

install-test:  ## Install the package with what the tests need only
	uv sync --locked --no-default-groups --group test

install-latest:  ## Install what the tests need in its newest versions, ignoring uv.lock
	uv venv --allow-existing
	uv pip install --upgrade --editable . --group test

lint:  ## Check the code style and formatting with ruff
	uv run ruff check .
	uv run ruff format --check .

format:  ## Format the code and apply the safe lint fixes
	uv run ruff check --fix .
	uv run ruff format .

typecheck:  ## Check the types with mypy and pyright, as for Windows
	uv run mypy src tests .github/scripts
	uv run python .github/scripts/check_pyright.py

test:  ## Run the tests
	uv run pytest

# Each version gets its own environment. A failure does not stop the loop, so
# that one run shows every version which fails.
test-all:  ## Run the tests on every supported Python version
	@failed=""; \
	for version in $(PYTHONS); do \
		echo "== Python $$version"; \
		uv run --isolated --no-default-groups --group test --python $$version pytest -q \
			|| failed="$$failed $$version"; \
	done; \
	if [ -n "$$failed" ]; then echo "Failed on:$$failed"; exit 1; fi; \
	echo "Passed on every version."

coverage:  ## Run the tests with a coverage report
	uv run pytest --cov --cov-report=term-missing:skip-covered --cov-report=xml

check: lint typecheck test docs  ## Run every check that CI runs

docs:  ## Build the HTML documentation, treating warnings as errors
	uv run sphinx-build -b html -W --keep-going docs docs/_build/html

docs-live:  ## Serve the documentation and rebuild it on changes
	uv run sphinx-autobuild docs docs/_build/html

docs-clean:  ## Remove the built and generated documentation
	rm -rf docs/_build

version:  ## Show the version derived from the git tags
	@uvx --quiet --with hatch-vcs hatchling version

build:  ## Build the source distribution and the wheel
	rm -rf dist
	uv build

check-release:  ## Check that the distributions have the version of a tag: TAG=v3.5.6
	uv run --no-project python .github/scripts/check_release_version.py "$$TAG"

check-line-endings:  ## Check that the text files of the distributions end lines with CRLF
	uv run --no-project python .github/scripts/check_line_endings.py dist/*

check-contents:  ## Check that the distributions hold the package and nothing else
	uv run --no-project python .github/scripts/check_contents.py dist/*

publish:  ## Upload the built distributions to PyPI
	uv publish

report-failure:  ## Open an issue about the failed daily run at RUN_URL; CI only
	uv run --no-project python .github/scripts/report_failed_tests.py "$$RUN_URL"

clean: docs-clean  ## Remove build, test and cache artifacts
	rm -rf dist htmlcov coverage.xml .coverage .coverage.* .pytest_cache .mypy_cache .ruff_cache
