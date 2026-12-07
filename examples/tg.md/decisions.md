---
type: Decision
---
# Decisions

What the team decided about replay, including what it decided not to build.

## Replay only unsent jobs

Only an unsent job may enter the outbound queue through manual replay; an unknown job stays blocked.

- motivated_by:: [[concepts#Unknown delivery]]
- decided_by:: [[people#Mira]] {role: driver, date: 2026-11-24}
- decided_by:: [[people#Tomas]] {role: consulted, date: 2026-11-24}

<option id="unsent-only" outcome="chosen">

Replay a job only before any attempt was dispatched. The receiver cannot have delivered it.

</option>

<option id="replay-unknown" outcome="rejected">

Replay an unknown job and trust the receiver to drop duplicates. The receipt gap drill showed the receiver had already delivered.

</option>

## Do not build bulk replay

The team declined a button that replays every unknown job for one receiver; one lost receipt would multiply into many duplicate deliveries.

- motivated_by:: [[decisions#Replay only unsent jobs]]
- decided_by:: [[people#Mira]] {role: driver, date: 2026-11-24, assisted_by: "Claude Code"}

## Reuse the original key for North Pier

A draft exception: replay an unknown North Pier job with its original delivery key. No person has decided it.

- proposed_by:: [[agents#Mira's coding agent]] {session: "North Pier pilot"}
