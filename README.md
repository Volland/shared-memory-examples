# Shared Memory for AI Coding Teams: companion

Runnable examples for the book [*Shared Memory for AI Coding Teams*](https://leanpub.com/sharedmemory) by Volodymyr Pavlyshyn.

The book follows one support ticket, a button that resends a missed delivery, from a conversation to a decision, a specification, a test and a team's memory. This repository holds everything the book runs: a Markdown vault of decisions, a small Python service with its tests, a typed map of who owns and knows what, and a bitemporal memory file.

Two tools carry the memory:

- [Typed Graph](https://typedgraph.org/) (`tg`) keeps what governs the code now: decisions, owners, requirements, and typed links from code and tests to both. It is plain Markdown in Git.
- [Tiramemsu](https://tiramemsu.com/) keeps what happened: every observation as a statement with its own id, when it was true and when the team learned it. Nothing is deleted.

## Run it

You need Python 3.9 or later and Node.js 18 or later.

```sh
git clone https://github.com/Volland/shared-memory-examples.git
cd shared-memory-examples
npm install -g @typedgraph/cli@0.31.0
make setup
source .venv/bin/activate
make check
```

`make setup` creates `.venv` and installs the one Python dependency, `tiramemsu==0.14.0`. `make check` runs every command in the book and ends with `All companion checks passed.` If something is missing, `python3 examples/doctor.py` says what and how to install it.

Without `make`: `python3 -m pip install -r requirements.txt`, then run the commands under each target in the [Makefile](Makefile).

## What is here

| Path | What it is | Chapters |
| --- | --- | --- |
| `examples/vault/` | Obsidian vault: the capability, the decision, its owner and evidence, the draft pilot | 6, 7, 11, 15 |
| `examples/replay.py` | The replay service and its two tests, annotated with `@tg` edges | 9, 10 |
| `examples/replay_histories.py` | A bounded check of 124 request histories | 12 |
| `examples/console.py` | What the console offers, checked against what the service accepts | 15, 16 |
| `examples/docs/`, `examples/openspec/` | The same rule as an OpenFlow capability and an OpenSpec delta | 9, 10 |
| `examples/tg.md/` | The section graph: decisions, concepts, people, teams, agents | 8, 26 |
| `examples/Types/` | The code ontology and the team ontology | 8, 17 |
| `examples/worked-review/` | A draft request and the decision that followed it | 18 |
| `examples/tiramemsu/` | Two clocks, conflict review and forks on a real Tiramemsu file | 19 to 23 |
| `examples/tandem/` | Seed `memory.db`, check the seam, build the context packet | 24, 26, 27 |
| `examples/templates/` | Intent note, collision check, agent retro, handoff card | 16 |
| `examples/measure/` | Score handoff drills and the asking ratio | 28 |
| `AGENTS.md`, `.mcp.json` | The working agreement and MCP servers for a coding agent | 13, 27 |

## The commands, by question

```sh
# What governs this capability, and who owns it?
tg validate --vault examples/vault --strict
tg --dir examples search --lexical "replay"
tg --dir examples section "tg.md/index#Manual replay"

# Which code implements the rule, and which test would catch a violation?
tg --dir examples trace openflow:delivery-replay --strict
tg --dir examples edges

# Who should I ask?
tg --dir examples cypher 'MATCH (p:Member)-[r:owns|knows_about]->(d:Decision)
  RETURN d.title, p.title, type(r), r.depth'

# What did the team know on Tuesday, and what changed since?
python3 examples/tiramemsu/two_clocks.py
python3 examples/tiramemsu/conflict_review.py
python3 examples/tiramemsu/agent_fork.py

# Do the two memories still agree?
python3 examples/tandem/seed_memory.py --fresh
python3 examples/tandem/seam_check.py
python3 examples/tandem/context_packet.py
```

## A live agent session

`.mcp.json` registers both memories for Claude Code: Typed Graph over `tg mcp`, and Tiramemsu read-only over `tiramemsu-mcp`. Install the second server once, seed the memory file, and start a session in this folder.

```sh
cargo install tiramemsu-mcp
python3 examples/tandem/seed_memory.py --fresh
claude
```

`AGENTS.md` is the working agreement the agent reads: build the context packet before editing, send "why" questions to the owner, write observations and never decisions.

## Open the vault in Obsidian

Open `examples/vault` as a vault and enable the [Typed Graph plugin](https://typedgraph.org/obsidian.html). Start with the note *Handoff*.

## Versions

The book's output was produced with Typed Graph CLI 0.31.0, Tiramemsu 0.14.0 and Python 3.12. The delivery service, North Pier and everyone named in the examples are fictional.

## License

MIT for the code and examples in this repository. See [LICENSE](LICENSE). The book's text is not part of this repository.
