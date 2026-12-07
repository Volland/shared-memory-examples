# Handoff

```graph-query
MATCH (d:Decision)-[:affects]->(c:Capability),
      (d)-[:owner]->(p:Person)
WHERE c.title = 'Delivery replay' AND d.status = 'active'
RETURN d.title AS decision, p.title AS owner
```
