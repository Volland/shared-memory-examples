# Shared Memory for AI Coding Teams: companion commands.
# Run every target from the repository root.

PY := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
TG := tg --dir examples

.PHONY: setup doctor check structure code memory tandem packet measure clean

setup:            ## create .venv and install the one Python dependency
	python3 -m venv .venv
	.venv/bin/python -m pip install --quiet --upgrade pip
	.venv/bin/python -m pip install --quiet -r requirements.txt
	@.venv/bin/python examples/doctor.py

doctor:           ## check that this machine can run the examples
	@$(PY) examples/doctor.py

check: structure code memory tandem measure   ## run everything the book runs
	@echo
	@echo "All companion checks passed."

structure:        ## Typed Graph: vault schema, links, ontology, spec trace
	tg validate --vault examples/vault --strict
	$(TG) check
	$(TG) ontology check
	$(TG) trace openflow:delivery-replay --strict

code:             ## the service, the console and the 124 request histories
	$(PY) examples/replay.py
	$(PY) examples/console.py
	$(PY) examples/replay_histories.py

memory:           ## Tiramemsu: two clocks, conflict review, forks
	$(PY) examples/tiramemsu/tandem_walkthrough.py
	$(PY) examples/tiramemsu/two_clocks.py
	$(PY) examples/tiramemsu/conflict_review.py
	$(PY) examples/tiramemsu/agent_fork.py

tandem:           ## seed memory.db, check the seam, build the context packet
	$(PY) examples/tandem/seed_memory.py --fresh
	$(PY) examples/tandem/seam_check.py
	! $(PY) examples/tandem/seam_check.py --as-of before-review
	! $(PY) examples/tandem/seam_check.py --rehearse-retraction "Receipt gap drill"
	$(PY) examples/tandem/context_packet.py

packet:           ## print the context packet for Delivery replay
	@$(PY) examples/tandem/context_packet.py

measure:          ## score the sample handoff drills and pulse answers
	$(PY) examples/measure/shared_space.py

clean:            ## remove generated files
	rm -rf memory.db memory.db-wal memory.db-shm examples/__pycache__ \
	  examples/*/__pycache__ .tg examples/.tg
