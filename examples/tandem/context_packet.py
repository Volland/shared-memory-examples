"""Assemble a context packet for one capability from both memories.

Run from the repository root:

    python3 examples/tandem/context_packet.py
    python3 examples/tandem/context_packet.py --as-of before-review

Every line names where it came from, so a reviewer can check it in seconds.
The script reads; it never writes to the vault or to memory.db.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

from tiramemsu import Database

from seam_check import check, read_vault, short, v


def tg(project, *args):
    out = subprocess.run(["tg", "--dir", project, "--json", *args],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def rows(project, query):
    return tg(project, "cypher", query)["rows"]


def packet(capability, spec, project, vault, db, tag,
           subject="NorthPier", predicate="key_retention"):
    lines = [f"Capability: {capability} (vault note)"]

    # 1. The vault: what governs the capability now, and what is only proposed.
    active_decisions = []
    for title, note in read_vault(vault).items():
        if capability not in note["edges"].get("affects", []):
            continue
        kind = note["fields"].get("type")
        status = note["fields"].get("status")
        owner = ", ".join(note["edges"].get("owner", [])) or "no owner"
        basis = ", ".join(note["edges"].get("based_on", [])) or "no evidence"
        if status == "active":
            label = "Active decision"
            active_decisions.append(title)
        else:
            label = f"{status.title()} {kind.lower()}"
        lines.append(f"{label}: {title} (owner: {owner}; based on: {basis})")

    # 2. Typed Graph: who else to ask, and what an agent proposed alone.
    if active_decisions:
        quoted = ", ".join(json.dumps(t) for t in active_decisions)
        for person, edge, depth in rows(project, (
                "MATCH (p:Member)-[r:owns|knows_about]->(d:Decision) "
                f"WHERE d.title IN [{quoted}] "
                "RETURN p.title, type(r), r.depth ORDER BY type(r) DESC")):
            lines.append(f"Ask: {person} ({edge}{', ' + depth if depth else ''})")
    for (title,) in rows(project, (
            "MATCH (d:Decision) OPTIONAL MATCH (d)-[:decided_by]->(p:Member) "
            "WITH d, count(p) AS deciders WHERE deciders = 0 RETURN d.title")):
        lines.append(f"Not decided by a person: {title}")

    # 3. Typed Graph: the requirement, its code boundary and its tests.
    for item in tg(project, "trace", spec):
        name = item["requirement"]["name"]
        code = ", ".join(f"{e['file']}#{e['symbol']}:{e['line']}"
                         for e in item["implementedBy"])
        tests = ", ".join(f"{e['symbol'].split('#')[-1]}:{e['line']}"
                          for e in item["verifiedBy"])
        lines.append(f"Requirement {name}: code {code}; tests {tests}")

    # 4. Tiramemsu: what is contested or withdrawn in the chosen view.
    blocks, reviews = check(db, vault, tag)
    when = f"as of {tag}" if tag else "now"
    for line in blocks:
        lines.append(f"Tiramemsu, {when}, BLOCK: {line}")
    for line in reviews:
        lines.append(f"Tiramemsu, {when}, REVIEW: {line}")
    view = db.as_of(tag=tag) if tag else db.now()
    if subject and predicate:
        for s in view.triples(s=v(subject), p=v(predicate)):
            lines.append(f"Tiramemsu, {when}: ({short(s.s)}, {predicate}, {s.o}) e{s.eid}")

    if blocks:
        lines.append("Instruction: explain the refusal under R1. Do not edit code "
                     "until the owner resolves every BLOCK line.")
    else:
        lines.append("Instruction: explain the refusal under R1. A change to the "
                     "rule goes to the owner first.")
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--capability", default="Delivery replay")
    parser.add_argument("--spec", default="openflow:delivery-replay")
    parser.add_argument("--project", default="examples")
    parser.add_argument("--vault", default="examples/vault")
    parser.add_argument("--db", default="memory.db")
    parser.add_argument("--subject", default="NorthPier")
    parser.add_argument("--predicate", default="key_retention")
    parser.add_argument("--as-of", metavar="TAG")
    args = parser.parse_args()

    if shutil.which("tg") is None:
        sys.exit("tg not found. Install it: npm install -g @typedgraph/cli")
    if not os.path.exists(args.db):
        sys.exit(f"{args.db} not found. Run: python3 examples/tandem/seed_memory.py --fresh")

    db = Database(args.db)
    lines = packet(args.capability, args.spec, args.project, args.vault, db,
                   args.as_of, args.subject, args.predicate)
    db.close()
    print("\n".join(lines))
    print(f"\n{len(lines)} lines.", file=sys.stderr)
