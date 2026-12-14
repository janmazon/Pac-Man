MAZEGEN=mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl
CONFIG=config.json

install:
	uv sync
	uv pip install $(MAZEGEN)

run: install
	uv run python pac-man.py $(CONFIG)

debug:
	uv run python -m pdb pac-man.py $(CONFIG)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -name "*.pyc" -delete

lint:
	uv run flake8 pac-man.py src
	uv run mypy pac-man.py src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 pac-man.py src
	uv run mypy pac-man.py src --strict

.PHONY: install run debug clean fclean lint lint-strict

.SILENT: