.PHONY: install run debug lint lint-strict clean test package

CONFIG ?= config.json
UV := uv
MAZEGENERATOR := mazegenerator-00001-py3-none-any.whl

install:
	$(UV) sync --all-extras
	UV_SKIP_WHEEL_FILENAME_CHECK=1 $(UV) pip install ./$(MAZEGENERATOR)

run:
	$(UV) run python3 pac-man.py $(CONFIG)

debug:
	$(UV) run python3 -m pdb pac-man.py $(CONFIG)

lint:
	$(UV) run flake8 . --exclude=.venv
	$(UV) run mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(UV) run flake8 . --exclude=.venv
	$(UV) run mypy . --strict

package:
	$(UV) run pyinstaller \
		--onefile \
		--name pacman \
		--hidden-import=mazegenerator \
		--add-data "config.json:." \
		pac-man.py

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache build dist
	find . -type d -name "__pycache__" -exec rm -rf {} +