# Manual replay

Governing decision: [Replay only unsent jobs](../../../vault/Replay%20only%20unsent%20jobs.md). Mira owns this decision.

- **R1** Only an unsent job may enter the outbound queue on manual replay. An unknown job must leave the queue untouched and the service must explain why replay is unavailable.

SC-001 exercises the unknown-job branch of R1. See [the scenario](spec.md).
