---
scenarios:
  - id: SC-001
    name: Refuse an unknown delivery
    given: The sender has no conclusive receipt and the job is unknown.
    when: Support requests manual replay directly at the service.
    then: The outbound queue is unchanged and the response explains that the delivery is unknown.
---
# Refuse an unknown delivery

SC-001 exercises [requirement R1](requirements.md).
