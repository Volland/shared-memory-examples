"""Job T-17 on two clocks, in a real Tiramemsu file.

Run from the repository root:  python3 examples/tiramemsu/two_clocks.py

Valid time is yours to state: when the claim was true in the world.
Transaction time belongs to the store: when memory learned it. You cannot
backdate it, so the script names the Tuesday shift with a tag instead.
"""
import os
import tempfile

from tiramemsu import Database, Iri

V = "urn:tiramemsu:v:"  # written v: in queries
AUTHOR = Iri("urn:tiramemsu:sys:author")


def v(name):
    return Iri(V + name)


def show(label, view):
    rows = [
        (s.p.value.rsplit(":", 1)[-1], s.o)
        for s in view.triples(s=v("T-17"))
    ]
    print(f"{label:<34} {rows}")
    return rows


with tempfile.TemporaryDirectory() as folder:
    db = Database(os.path.join(folder, "memory.db"))

    # Tuesday 10:03 UTC. Support has no conclusive receipt; Mira blocks replay.
    with db.transact() as tx:
        tx.assert_(v("T-17"), v("receipt_status"), "unknown",
                   valid_from="2026-12-01T10:03:00Z")
        tx.assert_(v("T-17"), v("replay_action"), "blocked",
                   valid_from="2026-12-01T10:03:00Z")
        tx.meta(AUTHOR, "support, Tuesday shift")
    receipt = tx.report.results[0]["eid"]
    with db.transact() as tx:
        tx.tag("tuesday-shift")

    # Friday 09:10 UTC. The receiver's ledger arrives. The delivery was accepted
    # on Tuesday at 10:02; the receipt status is corrected from Friday on.
    with db.transact() as tx:
        accepted = tx.assert_(v("T-17"), v("delivery_outcome"), "accepted",
                              valid_from="2026-12-01T10:02:00Z")
        tx.assert_(accepted, v("source"), "North Pier production ledger")
        tx.supersede(receipt, o="confirmed via ledger",
                     valid_from="2026-12-04T09:10:00Z")
        tx.meta(AUTHOR, "support, Friday shift")

    tuesday = show("As of the Tuesday shift:", db.as_of(tag="tuesday-shift"))
    friday = show("Now, valid Tuesday 10:02:30 UTC:",
                  db.now().valid_at("2026-12-01T10:02:30Z"))
    leak = show("Tuesday shift, valid 10:02:30 UTC:",
                db.as_of(tag="tuesday-shift").valid_at("2026-12-01T10:02:30Z"))
    current = show("Now, valid today:", db.now().valid_at("2026-12-07T00:00:00Z"))

    assert tuesday == [("receipt_status", "unknown"), ("replay_action", "blocked")]
    assert friday == [("delivery_outcome", "accepted")]
    assert leak == [], "Friday's receipt must not leak into Tuesday's view"
    assert ("receipt_status", "confirmed via ledger") in current

    print("\nEvery row ever written about the receipt, with both clocks:")
    for s in db.history().triples(s=v("T-17"), p=v("receipt_status")):
        closed = "open" if s.t_ret is None else f"closed in tx {s.t_ret} ({s.ret_kind})"
        print(f"  e{s.eid}: {s.o!r}, added in tx {s.t_add}, {closed}")

    db.close()
    print("\nTuesday's record survived Friday's correction.")
