"""Check the seam between the vault and Tiramemsu before a release.

Run from the repository root:

    python3 examples/tandem/seam_check.py
    python3 examples/tandem/seam_check.py --as-of before-review
    python3 examples/tandem/seam_check.py --rehearse-retraction "Receipt gap drill"

BLOCK: an active decision rests on evidence that was retracted, or memory
holds two values for one fact. REVIEW: a draft rests on retracted evidence.
The exit code is 1 when anything blocks, so CI can run it.
"""
import argparse
import os
import re
import sys
import tempfile

from tiramemsu import Database, Iri

V = "urn:tiramemsu:v:"
EDGE = re.compile(r"^(\w+)::\s*\[\[([^\]]+)\]\]", re.M)
FIELD = re.compile(r"^(\w+):\s*(.+)$", re.M)


def v(name):
    return Iri(V + name)


def short(term):
    return term.value.rsplit(":", 1)[-1] if isinstance(term, Iri) else str(term)


def read_vault(folder):
    """Notes by title, with frontmatter fields and typed edges."""
    notes = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        front, body = "", text
        if text.startswith("---"):
            _, front, body = text.split("---", 2)
        edges = {}
        for edge, target in EDGE.findall(body):
            edges.setdefault(edge, []).append(target)
        notes[name[:-3]] = {"fields": dict(FIELD.findall(front)), "edges": edges}
    return notes


def retracted_premises(db, note, until=None):
    """Statements recorded in a vault note and later withdrawn (directly or by cascade)."""
    history = db.history()
    by_eid = {s.eid: s for s in history.triples()}
    found = []
    for layer in history.triples(p=v("recorded_in"), o=note):
        fact = by_eid[layer.s.eid]
        withdrawn = fact.ret_kind in ("explicit", "cascade")
        if withdrawn and (until is None or fact.t_ret <= until):
            found.append(fact)
    return found


def check(db, vault, tag=None):
    until = None
    view = db.now()
    if tag is not None:
        until = next(t["t"] for t in db.tags() if t["name"] == tag)
        view = db.as_of(tag=tag)

    blocks, reviews = [], []
    for title, note in read_vault(vault).items():
        kind = note["fields"].get("type")
        status = note["fields"].get("status")
        for evidence in note["edges"].get("based_on", []):
            for fact in retracted_premises(db, evidence, until):
                line = (f"{kind} '{title}' rests on '{evidence}', where "
                        f"({short(fact.s)}, {short(fact.p)}, {fact.o}) "
                        f"was retracted in tx {fact.t_ret}")
                if kind == "Decision" and status == "active":
                    owner = ", ".join(note["edges"].get("owner", ["nobody"]))
                    blocks.append(f"{line}. Owner to review: {owner}")
                else:
                    reviews.append(line)

    for c in view.conflicts():
        values = ", ".join(
            f"{value.o!r} (by {', '.join(map(str, value.statements[0].authors))})"
            for value in c.values
        )
        blocks.append(f"Memory holds two values for ({short(c.s)}, {short(c.p)}): {values}")
    return blocks, reviews


def report(blocks, reviews):
    for line in blocks:
        print(f"BLOCK   {line}")
    for line in reviews:
        print(f"REVIEW  {line}")
    if not blocks:
        print("Seam check passed: no active decision rests on retracted "
              "evidence, and memory holds no open conflict.")
    return 1 if blocks else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default="memory.db")
    parser.add_argument("--vault", default="examples/vault")
    parser.add_argument("--as-of", metavar="TAG",
                        help="check memory as it stood at a tag")
    parser.add_argument("--rehearse-retraction", metavar="NOTE",
                        help="in a throwaway fork, retract what a note records")
    args = parser.parse_args()

    if not os.path.exists(args.db):
        sys.exit(f"{args.db} not found. Run: python3 examples/tandem/seed_memory.py --fresh")
    db = Database(args.db)

    if args.rehearse_retraction:
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "rehearsal.db")
            fork = db.fork(path, label="seam-rehearsal")
            trial = Database(path)
            with trial.transact() as tx:
                for layer in trial.now().triples(p=v("recorded_in"),
                                                 o=args.rehearse_retraction):
                    tx.retract(layer.s.eid)
            print(f"In a fork, retracted everything recorded in "
                  f"'{args.rehearse_retraction}'. The team's statements are untouched.")
            code = report(*check(trial, args.vault))
            trial.close()
            db.discard_fork(fork["uuid"], force=True)
        sys.exit(code)

    sys.exit(report(*check(db, args.vault, args.as_of)))
