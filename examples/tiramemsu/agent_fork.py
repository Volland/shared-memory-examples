"""Give an agent session its own copy of memory, then review what comes home.

Run from the repository root:  python3 examples/tiramemsu/agent_fork.py

A fork is a separate file. The session can write anything into it. Nothing
reaches the team's memory until someone previews the merge and accepts it.
"""
import os
import tempfile

from tiramemsu import Database, Iri

V = "urn:tiramemsu:v:"
AUTHOR = Iri("urn:tiramemsu:sys:author")
REASON = Iri("urn:tiramemsu:sys:reason")


def v(name):
    return Iri(V + name)


def retention(view):
    return sorted(s.o for s in view.triples(s=v("NorthPier"), p=v("key_retention")))


with tempfile.TemporaryDirectory() as folder:
    team_path = os.path.join(folder, "memory.db")
    fork_path = os.path.join(folder, "console-session.db")

    team = Database(team_path)
    with team.transact() as tx:
        claim = tx.assert_(v("NorthPier"), v("key_retention"), "24 hours",
                           valid_from="2026-12-03")
        tx.assert_(claim, v("source"), "receiver engineer, partner call")
        tx.meta(AUTHOR, "Mira")

    info = team.fork(fork_path, label="console-session")
    print(f"Forked the team memory at tx {info['forkT']} for one agent session.")

    session = Database(fork_path)
    with session.transact() as tx:
        tx.assert_(v("D-41"), v("sandbox_arrivals"), 2)
        guess = tx.assert_(v("NorthPier"), v("key_retention"), "72 hours",
                           valid_from="2026-12-03")
        tx.assert_(guess, v("source"), "inferred from a config comment")
        tx.meta(AUTHOR, "console agent")
    session.close()

    print(f"Team memory still says: {retention(team.now())}")
    assert retention(team.now()) == ["24 hours"]

    preview = team.preview_merge_back(fork_path)
    print("\nThe merge preview, before anything is written:")
    for row in preview["inserted"]:
        print(f"  + {row['p'].rsplit(':', 1)[-1]} = {row['o']!r}")
    assert preview["applied"] is False and preview["insertedTotal"] >= 2

    # The preview is a diff, and a clean diff can still carry a disagreement.
    # Merge, then ask the team memory where it now contradicts itself.
    team.merge_back(fork_path, expect=preview["digest"])
    conflicts = team.now().conflicts(p=v("key_retention"))
    print("\nAfter the merge, conflict review finds:")
    for c in conflicts:
        for value in c.values:
            for e in value.statements:
                source = e.source_layer[0] if e.source_layer else "no source"
                print(f"  {value.o!r:<11} e{e.eid}  source: {source}")
    assert len(conflicts) == 1

    loser = next(
        e.eid for value in conflicts[0].values if value.o == "72 hours"
        for e in value.statements
    )
    with team.transact() as tx:
        tx.retract(loser)
        tx.meta(AUTHOR, "Mira")
        tx.meta(REASON, "a config comment is not the receiver's commitment")
    print(f"\nMira retracts the guess. Team memory says: {retention(team.now())}")
    assert retention(team.now()) == ["24 hours"]
    assert [s.o for s in team.now().triples(s=v("D-41"))] == [2]
    print("The session's sandbox observation stayed.")
    team.close()
