# Review a pilot

```graph-query
MATCH (n)-[:affects]->(c:Capability)
WHERE c.title = 'Delivery replay'
RETURN n.title AS record, n.status AS status
ORDER BY record
```
