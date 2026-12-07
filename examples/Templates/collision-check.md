# Collision check: week of <date>

Fifteen minutes, in place of a status round. One question: whose work touches whose this week?

| Who | Changing | Under which decision or requirement | Touches whose work | Expected outcome for the shared case |
| --- | --- | --- | --- | --- |
| | | | | |

For every row where two people name the same decision, requirement or file:

- Do their expected outcomes agree? If not, who owns the decision?
- Which revision of the requirement did each read?
- Who talks to whom today, before either agent generates?

Start from the map: `tg --dir examples cypher --code annotated 'MATCH (c:CodeSymbol)-[:implements]->(d:Decision)<-[:owns]-(p:Member) RETURN c.name, d.title, p.title'`
