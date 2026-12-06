PYTHON ?= python
TRAIN_ARGS ?=
EVAL_ARGS ?=

.PHONY: install test lint type validate-dataset docker-image train eval demo ci

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m ruff check src rl tests

type:
	$(PYTHON) -m mypy

validate-dataset:
	$(PYTHON) -m rl.tasks.validate_dataset

docker-image:
	docker build -f docker/Dockerfile.sandbox -t autodev-sandbox:latest .

train:
	$(PYTHON) -m rl.train_grpo $(TRAIN_ARGS)

eval:
	$(PYTHON) -m rl.eval $(EVAL_ARGS)

demo:
	$(PYTHON) -m rl.train_grpo --dry-run --limit 3

ci: test lint type validate-dataset
