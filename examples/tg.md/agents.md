---
type: TeamAgent
---
# Agents

The coding agents that work in this repository, whom each acts for and how far it may go alone.

## Mira's coding agent

Claude Code, working for Mira; drafts replay changes and decision records for her review.

- acts_for:: [[people#Mira]] {scope: "replay.py, console.py, tg.md/decisions.md", autonomy: ask-first}
- knows_about:: [[decisions#Replay only unsent jobs]] {depth: working}
- hands_off_to:: [[agents#Review agent]] {via: "the pull request description", when: "a change touches replay"}

## Review agent

A CI review agent; checks every replay change against the decisions it touches.

- acts_for:: [[teams#Delivery engineering]] {scope: "read only", autonomy: autonomous}
