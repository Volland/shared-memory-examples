---
schema:
  properties:
    status: {kind: text, required: true, values: [active, superseded]}
  edges:
    affects: Capability
    owner: {target: Person, required: true}
    based_on: Evidence
---
