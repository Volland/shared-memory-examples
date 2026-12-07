"""Two retention claims and a misfiled premise, in a real Tiramemsu file.

Run from the repository root:  python3 examples/tiramemsu/conflict_review.py

Nothing here picks a winner. `conflicts` shows who said what, `dependents`
shows what a retraction would take down, and a person makes both calls.
"""
import os
import tempfile

from tiramemsu import Database, Iri

V = "urn:tiramemsu:v:"
AUTHOR = Iri("urn:tiramemsu:sys:author")
REASON = Iri("urn:tiramemsu:sys:reason")


def v(name):
    return Iri(V + name)


with tempfile.TemporaryDirectory() as folder:
    db = Database(os.path.join(folder, "memory.db"))

    # The receiver engineer's promise, recorded by Mira after the partner call.
    with db.transact() as tx:
        claim = tx.assert_(v("NorthPier"), v("key_retention"), "24 hours",
                           valid_from="2026-12-03")
        tx.assert_(claim, v("source"), "receiver engineer, partner call")
        tx.meta(AUTHOR, "Mira")

    # A patch author's agent reads a sender timeout and records its own figure.
    with db.transact() as tx:
        claim = tx.assert_(v("NorthPier"), v("key_retention"), "48 hours",
                           valid_from="2026-12-03")
        tx.assert_(claim, v("source"), "sender timeout in a pull request")
        tx.meta(AUTHOR, "patch author's agent")
    patch_claim = tx.report.results[0]["eid"]

    print("Open conflicts:")
    conflicts = db.now().conflicts()
    for c in conflicts:
        print(f"  {c.s.value.rsplit(':', 1)[-1]} {c.p.value.rsplit(':', 1)[-1]}")
        for value in c.values:
            for e in value.statements:
                print(f"    {value.o!r:<11} e{e.eid}  by {e.authors[0]}"
                      f"  source: {e.source_layer[0]}")
    assert len(conflicts) == 1 and len(conflicts[0].values) == 2

    # A sandbox result was filed as production evidence, and a draft pull
    # request leaned on it.
    with db.transact() as tx:
        premise = tx.assert_(v("NorthPier"), v("production_dedup_verified"), True)
        tx.assert_(premise, v("source"), "North Pier sandbox report")
    premise = tx.report.results[0]["eid"]
    with db.transact() as tx:
        tx.derive(v("draft-pr"), v("recommends"),
                  "enable replay for unknown North Pier jobs", [premise])
        tx.meta(AUTHOR, "patch author's agent")

    print("\nBefore retracting the premise, ask what stands on it:")
    standing = {s.eid: s for s in db.now().triples()}
    for eid in db.now().dependents(premise):
        s = standing[eid]
        if s.p == v("recommends"):
            print(f"  e{eid}: draft-pr recommends {s.o!r}")
    assert [s.o for s in db.now().triples(p=v("recommends"))]

    with db.transact() as tx:
        tx.retract(premise)
        tx.meta(AUTHOR, "support engineer")
        tx.meta(REASON, "sandbox report misfiled as production evidence")
    cascaded = [r for r in tx.report.retracted if r["kind"] == "cascade"]
    print(f"\nRetracted the premise; {len(cascaded)} dependent rows went with it.")
    assert db.now().triples(p=v("recommends")) == []

    print("The recommendation is gone from now and still in history:")
    for s in db.history().triples(p=v("recommends")):
        print(f"  e{s.eid}: added in tx {s.t_add}, closed in tx {s.t_ret} ({s.ret_kind})")
    why = db.history().sparql(
        "SELECT DISTINCT ?who ?why WHERE "
        "{ ?r tm:txRetracted ?t . ?t sys:author ?who ; sys:reason ?why }"
    )
    for row in why:
        print(f"  retracted by {row['who']}: {row['why']}")

    # Mira asks the receiver owner, who confirms 24 hours. She withdraws the
    # other claim with a reason. It stays readable in history.
    with db.transact() as tx:
        tx.retract(patch_claim)
        tx.meta(AUTHOR, "Mira")
        tx.meta(REASON, "a sender timeout does not change what the receiver retains")
    assert db.now().conflicts() == []
    print("\nOpen conflicts after Mira's review: none.")
    db.close()
