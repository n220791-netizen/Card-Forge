.PHONY: test lint analyze build clean fmt typecheck quality self-init

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

lint:
	PYTHONPATH=src python -m cardforge lint --root .

analyze:
	PYTHONPATH=src python -m cardforge analyze --root .

self-init:
	PYTHONPATH=src python -m cardforge init --root . --type research-repo --name "CardForge" --description "Offline evidence-backed trust cards and release-readiness checks for AI repositories." --license "Apache-2.0" --author "CardForge Maintainers" --repository-url "https://github.com/rizardo-maker/Card-Forge" --yes --force

fmt:
	ruff format .

typecheck:
	mypy src/cardforge

quality:
	ruff check .
	ruff format --check .
	mypy src/cardforge

build:
	python -m pip install --upgrade build twine
	python -m build

twine-check:
	python -m twine check dist/*

clean:
	rm -rf build dist src/*.egg-info .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
