---
type: Decision
status: active
---
# Replay only unsent jobs

affects:: [[Delivery replay]]
owner:: [[Mira]]
based_on:: [[Receipt gap drill]]

A customer report can start an investigation. Only an unsent job is eligible for manual replay. A missing receipt leaves the outcome unknown. Reconsider when a receiver supplies a durable deduplication guarantee.

Proposed OpenSpec change: [Guard manual replay](../openspec/changes/guard-manual-replay/specs/delivery-replay/spec.md).
