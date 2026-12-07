"""Build memory.db: the delivery desk's history as Tiramemsu statements.

Run from the repository root:  python3 examples/tandem/seed_memory.py --fresh

Each observation carries a `recorded_in` layer naming the vault note that
describes it. That one layer is the seam between the two memories: the seam
check and the context packet follow it from a Decision's `based_on` link to
the statements behind the evidence.
"""
import argparse
import os
import sys

from tiramemsu import Database, Iri

V = "urn:tiramemsu:v:"
AUTHOR = Iri("urn:tiramemsu:sys:author")
REASON = Iri("urn:tiramemsu:sys:reason")


def v(name):
    return Iri(V + name)


def record(db, author, note, facts, source=None):
    """Assert facts in one transaction, each tied to the vault note behind it."""
    per_fact = 3 if source else 2  # the fact, its recorded_in layer, its source
    with db.transact() as tx:
        for s, p, o, valid_from in facts:
            ref = tx.assert_(v(s), v(p), o, valid_from=valid_from)
            tx.assert_(ref, v("recorded_in"), note)
            if source:
                tx.assert_(ref, v("source"), source)
        tx.meta(AUTHOR, author)
    results = tx.report.results
    return [results[i * per_fact]["eid"] for i in range(len(facts))]


def tag(db, name):
    with db.transact() as tx:
        tx.tag(name)


def retract(db, eid, author, reason):
    with db.transact() as tx:
        tx.retract(eid)
        tx.meta(AUTHOR, author)
        tx.meta(REASON, reason)


def seed(path):
    db = Database(path, text_index=True)

    # Tuesday: no receipt, replay blocked.
    receipt, _ = record(db, "support, Tuesday shift", "Tuesday delivery review", [
        ("T-17", "receipt_status", "unknown", "2026-12-01T10:03:00Z"),
        ("T-17", "replay_action", "blocked", "2026-12-01T10:03:00Z"),
    ])
    tag(db, "tuesday-shift")

    # Friday: the receiver's ledger arrives.
    record(db, "support, Friday shift", "Tuesday delivery review", [
        ("T-17", "delivery_outcome", "accepted", "2026-12-01T10:02:00Z"),
    ])
    with db.transact() as tx:
        tx.supersede(receipt, o="confirmed via ledger",
                     valid_from="2026-12-04T09:10:00Z")
        tx.meta(AUTHOR, "support, Friday shift")

    # The evidence behind the active decision.
    record(db, "Mira", "Receipt gap drill", [
        ("receipt-gap-drill", "receiver_recorded_delivery", True, None),
        ("receipt-gap-drill", "sender_outcome", "unknown", None),
    ])

    # The sandbox pilot, and one claim filed under the wrong environment.
    record(db, "support engineer", "North Pier sandbox report", [
        ("D-41", "sandbox_arrivals", 2, None),
        ("D-41", "sandbox_customer_visible_deliveries", 1, None),
    ])
    (premise,) = record(db, "support engineer", "North Pier sandbox report", [
        ("NorthPier", "production_dedup_verified", True, None),
    ])
    with db.transact() as tx:
        tx.derive(v("draft-pr"), v("recommends"),
                  "enable replay for unknown North Pier jobs", [premise])
        tx.meta(AUTHOR, "patch author's agent")

    # Two retention claims.
    record(db, "Mira", "North Pier pilot", [
        ("NorthPier", "key_retention", "24 hours", "2026-12-03"),
    ], source="receiver engineer, partner call")
    (patch_claim,) = record(db, "patch author's agent", "North Pier pilot", [
        ("NorthPier", "key_retention", "48 hours", "2026-12-03"),
    ], source="sender timeout in a pull request")
    tag(db, "before-review")

    # The review: one premise withdrawn, one claim withdrawn, both with reasons.
    retract(db, premise, "support engineer",
            "sandbox report misfiled as production evidence")
    retract(db, patch_claim, "Mira",
            "a sender timeout does not change what the receiver retains")
    tag(db, "reviewed")

    live = len(db.now().triples())
    ever = len(db.history().triples())
    db.close()
    return live, ever


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default="memory.db")
    parser.add_argument("--fresh", action="store_true",
                        help="replace an existing file instead of stopping")
    args = parser.parse_args()

    if os.path.exists(args.db):
        if not args.fresh:
            sys.exit(f"{args.db} already exists. Pass --fresh to rebuild it.")
        for suffix in ("", "-wal", "-shm"):
            if os.path.exists(args.db + suffix):
                os.remove(args.db + suffix)

    live, ever = seed(args.db)
    print(f"Wrote {args.db}: {live} live statements, {ever} ever recorded.")
    print("Tags: tuesday-shift, before-review, reviewed.")
