# Forecast evaluation: a practical guide. Build and check, from this folder.
#
#   make setup      the environment and its kernel, once
#   make data       download the public files, check them against data/manifest.json
#   make artifacts  run the experiments: results to artifacts/   [PARTS="part03 part04"]
#   make covers     draw the figure at the top of every page     [PARTS="part03"]
#   make test       identities, leak checks, the numbers typed on every page, and
#                   each widget's JavaScript against the package (needs Node)
#   make lint       ruff, read-only
#   make words      the 1,000-word limit of every page
#   make render     render the twelve pages, one at a time
#   make browser    press every widget in a headless Chrome, light and dark
#   make verify     lint, test and words: everything that needs no render
#
# Every recipe names its interpreter. A bare `python` is not this environment's.

REPO := $(abspath ../..)
VENV := $(REPO)/.venv-ts-metrics
PY := $(VENV)/bin/python
# -P keeps this folder off the import path: only src/ is importable.
RUN := PYTHONPATH=src "$(PY)" -P
KERNEL := ts-metrics-series-blog
PAGES := index $(basename $(sort $(wildcard part-*.qmd)))
PARTS ?=

# The environment lives in the main checkout, because a kernel stores an absolute
# path. A worktree links to it (ENVIRONMENTS.md), and this target then keeps it.
setup:
	@if [ -x "$(PY)" ]; then \
	  echo "kept     $(VENV)"; \
	elif [ "$$(git rev-parse --path-format=absolute --git-dir)" != "$$(git rev-parse --path-format=absolute --git-common-dir)" ]; then \
	  echo "setup: this is a git worktree. Build .venv-ts-metrics in the main checkout and link it here (ENVIRONMENTS.md)."; exit 2; \
	else \
	  UV_PYTHON_PREFERENCE=only-managed uv venv --python 3.12 "$(VENV)" && \
	  uv pip install --python "$(PY)" -r requirements.txt; \
	fi
	@if "$(PY)" -c "import sys;from jupyter_client.kernelspec import KernelSpecManager as K;sys.exit(0 if '$(KERNEL)' in K().find_kernel_specs() else 1)"; then \
	  echo "kept     kernel $(KERNEL)"; \
	else \
	  "$(PY)" -m ipykernel install --user --name $(KERNEL); \
	fi

# Downloads what is missing. Set TSM_OFFLINE=1 to forbid that: the experiments then
# run on made-up stand-ins, and every page built from them says so.
data:
	$(RUN) -m ts_metrics_eval.data

# After a download you trust: record the hashes of the files that are there.
data-accept:
	$(RUN) -m ts_metrics_eval.data --accept

artifacts:
	$(RUN) -m ts_metrics_eval.experiments $(PARTS)

covers:
	$(RUN) -m ts_metrics_eval.covers $(PARTS)

test:
	"$(PY)" -P -m pytest -q -p no:cacheprovider tests

lint:
	"$(REPO)/.venv/bin/ruff" check src tests
	"$(REPO)/.venv/bin/ruff" format --check src tests

words:
	@$(MAKE) -C "$(REPO)" --no-print-directory wordcount \
	  PATHS="$(addprefix posts/ts-metrics-series/,$(addsuffix .qmd,$(PAGES)))" ARGS="--limit 1000"

# One page at a time: a single-page render always runs the page's code, so it shows
# the artifacts as they are now. The project render (`make render` at the root of
# the repository) reuses the stored output of a page whose source did not change.
render:
	@for page in $(PAGES); do \
	  if out=$$($(MAKE) -C "$(REPO)" --no-print-directory render-post SLUG=ts-metrics-series PAGE=$$page 2>&1); then \
	    echo "render: $$page"; \
	  else \
	    printf '%s\n' "$$out" | tail -30; echo "render: $$page failed"; exit 1; \
	  fi; \
	done

# Needs the rendered pages in docs/, node, and Google Chrome.
browser:
	@for page in $(PAGES); do for theme in light dark; do \
	  if [ $$theme = dark ]; then flag=--dark; else flag=; fi; \
	  if out=$$(tests/browser/check.sh $$page $$flag --random 200 2>&1); then \
	    echo "browser: $$page ($$theme)"; \
	  else \
	    printf '%s\n' "$$out" | tail -40; echo "browser: $$page ($$theme) failed"; exit 1; \
	  fi; \
	done; done

verify: lint test words

.PHONY: setup data data-accept artifacts covers test lint words render browser verify
