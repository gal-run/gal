# GAL Runtime: the checks to run before you send a change. `make` lists them.
# On this machine they need git and Python 3, and Node 24 for the scanner's tests. `make container-check` runs the same checks in a pinned
# container and needs only Docker or Podman: Ubuntu 24.04 by digest, Node by checksum (docker/contributor/Dockerfile). GNU Make 3.81 or newer.
.DEFAULT_GOAL := help

IMAGE  ?= gal-contributor:local
ENGINE ?= $(shell command -v docker 2>/dev/null || command -v podman 2>/dev/null)
BASE   ?= origin/main
STUDY  ?=
# What a container run may do: no network, a read-only root and a read-only copy of this tree, no capabilities, one tmpfs to write in.
RUN_FLAGS = --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/work -v "$(CURDIR)":/work:ro -w /work

.PHONY: help check hidden-text test-scripts test-scan patch-check check-study check-studies container-image container-check

help: ## list the targets
	@awk -F':.*## ' '/^[a-zA-Z_-]+:.*## /{printf "  %-17s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

check: hidden-text test-scripts test-scan ## everything that must pass before you send a change (the same in the container)

hidden-text: ## no invisible or direction-changing characters in any tracked file
	python3 -I scripts/check_hidden_text.py

test-scripts: ## every scripts/test_*.py
	@set -- scripts/test_*.py; if [ ! -e "$$1" ]; then echo "no scripts/test_*.py in this tree"; exit 0; fi; for t in "$$@"; do echo "== $$t"; python3 -I "$$t" || exit 1; done

test-scan: ## the config-scan tests, when the scanner is in this tree (needs Node 24)
	@d=research/agent-configuration/config-scan; if [ ! -f $$d/package.json ]; then echo "no config-scan in this tree"; exit 0; fi; cd $$d && node --test test/*.test.mjs

patch-check: ## what scripts/check_patch.py finds in the commits since BASE (default origin/main); exits 1 on an error
	@if [ ! -f scripts/check_patch.py ]; then echo "scripts/check_patch.py is not in this tree"; exit 0; fi; python3 -I scripts/check_patch.py --git "$(BASE)..HEAD"

check-study: ## run one study's check, e.g. make check-study STUDY=012-minimal-configuration
	@[ -n "$(STUDY)" ] || { echo "say which: make check-study STUDY=<folder name>"; exit 2; }; c=$$(ls research/*/"$(STUDY)"/check.sh 2>/dev/null | head -1); [ -n "$$c" ] || { echo "no check.sh for $(STUDY)"; exit 2; }; cd "$$(dirname "$$c")" && bash check.sh

check-studies: ## every study's check.sh, then the list of those that failed (012, E007, E008, H001 and H002 need Lean 4, which the image does not carry)
	@fail=""; for c in research/*/*/check.sh; do echo "== $$c"; (cd "$$(dirname "$$c")" && bash check.sh) || fail="$$fail $$(basename "$$(dirname "$$c")")"; done; if [ -n "$$fail" ]; then echo "FAILED:$$fail"; exit 1; fi

container-image: ## build the pinned image with Docker or Podman
	@[ -n "$(ENGINE)" ] || { echo "install Docker or Podman, or run the checks on this machine: make check"; exit 2; }
	$(ENGINE) build -t $(IMAGE) docker/contributor

container-check: container-image ## the same checks in the pinned image: no network, a read-only tree
	$(ENGINE) run $(RUN_FLAGS) $(IMAGE) make check
