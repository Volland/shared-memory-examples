# Tiramemsu examples

These scripts support chapters 19 to 23 of *Shared Memory for AI Coding Teams*. Run them from the repository root.

| Script | Needs | What it shows |
| --- | --- | --- |
| `tandem_walkthrough.py` | standard library only | A small Python model of append-only, two-clock semantics, paired with the vault |
| `two_clocks.py` | `tiramemsu` | Job T-17 across Tuesday and Friday: `as_of`, `valid_at`, `supersede`, `history` |
| `conflict_review.py` | `tiramemsu` | Two retention claims in `conflicts`; a misfiled premise, its `dependents`, a retraction with author and reason |
| `agent_fork.py` | `tiramemsu` | A fork per agent session, a merge preview, conflict review after the merge |

```sh
python3 -m pip install -r requirements.txt
python3 examples/tiramemsu/two_clocks.py
python3 examples/tiramemsu/conflict_review.py
python3 examples/tiramemsu/agent_fork.py
```

Each script builds its memory file in a temporary folder and checks its own output with assertions, so a clean exit means the behaviour in the book still holds for your installed version.

The persistent file used by the seam check, the context packet and the MCP server is built by `examples/tandem/seed_memory.py`.
