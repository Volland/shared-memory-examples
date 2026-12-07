---
id: PROPOSAL-NORTH-PIER
status: draft
environment_under_review: production
governing_requirement: R1
---

# North Pier replay request

Support wants a way to recover an unknown job using its original key.
R1 currently requires the service to refuse that request.

<reference source="North Pier sandbox report">

Two arrivals six minutes apart produced one customer-visible delivery
in the sandbox account.

</reference>

<open_questions>

Who owns production key retention? What happens if a replay reaches
the receiver after the key expires?

</open_questions>
