# The whole series, from an empty environment to the rendered pages:
#
#   make setup data test render check-links      # the stored results, in a few minutes
#   make smoke test render REPLACE=1             # every step again, on small samples
#   make sweeps covers test render check-links   # the real numbers, about five hours on eight cores
#
# These targets build a stand-alone copy in _site/. The pages of the published blog come from
# `make render` two folders up.

# The environment: the one that the blog's kernel uses, or .venv in this folder elsewhere.
BLOG_VENV := ../../.venv-model-fit-scaling
VENV ?= $(if $(wildcard $(BLOG_VENV)/bin/python),$(BLOG_VENV),.venv)
PYTHON := $(VENV)/bin/python
RUN := PYTHONPATH=src $(PYTHON) -m
KERNEL := model-fit-scaling-blog

# The blog pins this Quarto, and `make quarto` two folders up installs it here.
QUARTO_VERSION := 1.6.40
QUARTO_HOME := $(HOME)/.local/share/quarto/$(QUARTO_VERSION)
QUARTO ?= $(if $(wildcard $(QUARTO_HOME)/bin/quarto),$(QUARTO_HOME)/bin/quarto,quarto)

# DATASET="synth-logit mnist" limits `sweeps` and `smoke` to some of the data sets.
OPTIONS := $(if $(DATASET),--dataset $(DATASET)) $(if $(WORKERS),--workers $(WORKERS))

all: test render check-links

# Python 3.12 with the pinned packages, and the Jupyter kernel that the pages name. A kernel
# that is there already stays as it is, since it may belong to another checkout.
setup:
	test -x $(PYTHON) || UV_PYTHON_PREFERENCE=only-managed uv venv --python 3.12 $(VENV)
	uv pip install -p $(PYTHON) -r requirements.txt
	@$(PYTHON) -c "from jupyter_client.kernelspec import KernelSpecManager as K; raise SystemExit('$(KERNEL)' not in K().find_kernel_specs())" \
	  || $(PYTHON) -m ipykernel install --user --name $(KERNEL)

# Download what is missing and compare it with the hashes in data/manifest.json.
data:
	$(RUN) fit_scaling.data

# Everything at toy size: it checks the whole chain, and its numbers mean nothing. They take the
# place of the full results, so this stops unless REPLACE=1 says that it may. Afterwards
# `git restore artifacts` brings the committed results back.
smoke:
	$(RUN) fit_scaling.run_sweeps --smoke $(if $(filter 1,$(REPLACE)),--replace) $(OPTIONS)

# The real thing. An interrupted run carries on where it stopped.
sweeps:
	$(RUN) fit_scaling.run_sweeps $(OPTIONS)

# Which results are there, and whether the code has moved on since.
status:
	$(RUN) fit_scaling.run_sweeps --list

# figs/*.png, drawn from the results. Look at them afterwards.
covers:
	$(RUN) fit_scaling.covers

test:
	$(PYTHON) -m pytest -q -p no:cacheprovider tests

render:
	@v=$$("$(QUARTO)" --version 2>/dev/null); test "$$v" = "$(QUARTO_VERSION)" \
	  || { echo "$(QUARTO) is $${v:-missing}; the pages need $(QUARTO_VERSION)"; exit 1; }
	QUARTO_PYTHON="$(abspath $(PYTHON))" "$(QUARTO)" render .

# ARGS=--external also asks the web sites that the pages cite.
check-links:
	$(RUN) fit_scaling.check_links _site $(ARGS)

.PHONY: all setup data smoke sweeps status covers test render check-links
