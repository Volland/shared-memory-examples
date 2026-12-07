# Working agreement for coding agents in this repository

This repository keeps two memories. Read both before you change code, and
write to each only in the way described here.

## Before you edit

1. Build the context packet: `python3 examples/tandem/context_packet.py`.
   Each line names its source. If a line starts with `BLOCK`, stop and tell
   the person you work for which owner has to resolve it.
2. Find the governing decision through the capability, not through the words
   in the ticket: `tg --dir examples search --lexical "<term>"`, then
   `tg --dir examples section "<id>"`.
3. Find the code and test boundary with `tg --dir examples edges` and
   `tg --dir examples trace openflow:delivery-replay --strict`.

## Route people to each other

When a question is about why a rule exists or whether it can change, name the
owner and stop. Look the owner up:

    tg --dir examples cypher 'MATCH (p:Member)-[r:owns|knows_about]->(d:Decision)
      RETURN d.title, p.title, type(r), r.depth'

Answer "how" questions yourself. Send "why" and "may we" questions to a person.

## What you may write

- Tiramemsu (`memory.db`): observations, with a source and a `recorded_in`
  layer naming the vault note they belong to. Work in a fork during a session;
  a person previews and accepts the merge.
- The vault and `tg.md/`: drafts only. You may add a Proposal or a Decision
  with `proposed_by`. You may not add `decided_by`, change a `status`, or
  change an `owner`. Only people decide.
- Never delete a note to make a check pass. Never retract a statement without
  an author and a reason.

## Before you finish

Run `make check`. Say in the pull request which decision the change falls
under, who owns it, and that an agent assisted.
