---
specs: ["openflow:delivery-replay"]
---
# Manual replay

Mira owns the rule that only unsent jobs may enter the outbound queue through manual replay. An operator who sees an unknown outcome should investigate the receipt gap. The service explains its refusal and leaves the queue untouched by that request.
