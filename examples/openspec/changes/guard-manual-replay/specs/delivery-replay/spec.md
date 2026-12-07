Governing decision: [Replay only unsent jobs](../../../../../vault/Replay%20only%20unsent%20jobs.md).

## ADDED Requirements

### Requirement: Guard manual replay
The service SHALL queue only unsent jobs and SHALL explain a refusal.

#### Scenario: An unknown delivery
- **WHEN** support requests manual replay of a job with an unknown outcome
- **THEN** the outbound queue remains unchanged
- **AND** the response explains that the delivery is unknown

#### Scenario: An unsent delivery requested twice
- **WHEN** support requests manual replay of the same unsent job twice
- **THEN** the queue gains one entry for that job
- **AND** the second response explains that the job is already queued
