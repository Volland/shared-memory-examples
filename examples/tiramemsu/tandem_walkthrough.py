"""Self-contained tandem walkthrough of Tiramemsu (bitemporal transactional memory)
paired with the Typed Graph companion vault (examples/vault).

Models Tiramemsu's append-only statement semantics (eid, s, p, o, valid time,
transaction time, provenance, supersede, retract, dependents, and conflicts)
using only the Python standard library so readers can run it out of the box.
"""
from dataclasses import dataclass, field
from pathlib import Path
import re
import unittest


@dataclass
class Statement:
    eid: str
    s: str
    p: str
    o: str
    valid_from: str
    tx_added: str
    source: str
    valid_to: str = "9999-12-31T23:59:59Z"
    tx_retracted: str = "9999-12-31T23:59:59Z"
    derived_from: tuple = field(default_factory=tuple)
    superseded_by: str = ""


class AppendOnlyMemory:
    """Minimal bitemporal statement store enforcing never-forget semantics."""

    def __init__(self):
        self._rows = {}
        self._seq = 0

    def assert_statement(
        self, s, p, o, *, valid_from, tx_time, source, derived_from=()
    ):
        for row in self._rows.values():
            if (
                row.s == s
                and row.p == p
                and row.o == o
                and row.valid_from == valid_from
                and row.tx_retracted == "9999-12-31T23:59:59Z"
            ):
                return row.eid
        self._seq += 1
        eid = f"e{self._seq}"
        self._rows[eid] = Statement(
            eid=eid,
            s=s,
            p=p,
            o=o,
            valid_from=valid_from,
            tx_added=tx_time,
            source=source,
            derived_from=tuple(derived_from),
        )
        return eid

    def supersede(self, old_eid, new_o, *, valid_from, tx_time, source):
        old = self._rows[old_eid]
        old.tx_retracted = tx_time
        new_eid = self.assert_statement(
            old.s, old.p, new_o, valid_from=valid_from, tx_time=tx_time, source=source
        )
        old.superseded_by = new_eid
        return new_eid

    def retract(self, eid, *, tx_time):
        self._rows[eid].tx_retracted = tx_time

    def as_of(self, tx_time, *, valid_at=None):
        """Return statements known as of tx_time (optionally filtered by valid_at)."""
        results = []
        for row in self._rows.values():
            if row.tx_added <= tx_time < row.tx_retracted:
                if valid_at is None or (row.valid_from <= valid_at < row.valid_to):
                    results.append(row)
        return results

    def conflicts(self, tx_time):
        """Return (s, p) pairs with multiple active distinct values at tx_time."""
        grouped = {}
        for row in self.as_of(tx_time):
            grouped.setdefault((row.s, row.p), set()).add(row.o)
        return {k: sorted(v) for k, v in grouped.items() if len(v) > 1}

    def dependents(self, root_eid):
        """Find all statement IDs transitively derived from root_eid."""
        seen = []
        queue = [root_eid]
        while queue:
            current = queue.pop(0)
            for row in self._rows.values():
                if current in row.derived_from and row.eid not in seen:
                    seen.append(row.eid)
                    queue.append(row.eid)
        return seen


def read_active_vault_decision(vault_path):
    """Read status and owner from the Typed Graph Decision note."""
    note = (Path(vault_path) / "Replay only unsent jobs.md").read_text(encoding="utf-8")
    status = re.search(r"^status:\s*(\S+)", note, re.MULTILINE).group(1)
    owner = re.search(r"^owner::\s*\[\[([^\]]+)\]\]", note, re.MULTILINE).group(1)
    return {"title": "Replay only unsent jobs", "status": status, "owner": owner}


class TandemWalkthroughTests(unittest.TestCase):
    def test_t17_two_clocks_never_overwrite_tuesday(self):
        mem = AppendOnlyMemory()
        tue_1002 = "2026-03-10T10:02:00Z"
        tue_1003 = "2026-03-10T10:03:00Z"
        fri_0910 = "2026-03-13T09:10:00Z"

        # Tuesday 10:03 UTC: support has no receipt; Mira keeps replay blocked.
        e_receipt = mem.assert_statement(
            "T-17",
            "receipt_status",
            "unknown",
            valid_from=tue_1003,
            tx_time=tue_1003,
            source="Tuesday delivery review",
        )
        mem.assert_statement(
            "T-17",
            "replay_action",
            "blocked",
            valid_from=tue_1003,
            tx_time=tue_1003,
            source="R1",
            derived_from=(e_receipt,),
        )

        # Friday 09:10 UTC: receiver ledger arrives showing acceptance Tuesday 10:02 UTC.
        mem.assert_statement(
            "T-17",
            "delivery_outcome",
            "accepted",
            valid_from=tue_1002,
            tx_time=fri_0910,
            source="North Pier production ledger",
        )
        mem.supersede(
            e_receipt,
            "confirmed_via_ledger",
            valid_from=fri_0910,
            tx_time=fri_0910,
            source="North Pier production ledger",
        )

        # Retrospective as_of Tuesday 10:03 UTC sees only what Tuesday's shift knew.
        tuesday_view = {(r.p, r.o) for r in mem.as_of(tue_1003)}
        self.assertEqual(
            tuesday_view,
            {("receipt_status", "unknown"), ("replay_action", "blocked")},
        )

        # Friday's knowledge about valid_at Tuesday 10:02 UTC shows acceptance.
        friday_about_tue_1002 = {
            (r.p, r.o) for r in mem.as_of(fri_0910, valid_at=tue_1002)
        }
        self.assertEqual(friday_about_tue_1002, {("delivery_outcome", "accepted")})

    def test_tandem_blocks_promotion_on_conflict_and_retracted_premise(self):
        vault_dir = Path(__file__).resolve().parent.parent / "vault"
        active_decision = read_active_vault_decision(vault_dir)
        self.assertEqual(active_decision["status"], "active")
        self.assertEqual(active_decision["owner"], "Mira")

        mem = AppendOnlyMemory()
        t1 = "2026-03-14T10:00:00Z"
        t2 = "2026-03-15T11:00:00Z"
        t3 = "2026-03-15T12:00:00Z"

        # Receiver owner states 24h retention; a later patch author claims 48h.
        mem.assert_statement(
            "NorthPier",
            "key_retention",
            "24 hours",
            valid_from=t1,
            tx_time=t1,
            source="Receiver engineer",
        )
        mem.assert_statement(
            "NorthPier",
            "key_retention",
            "48 hours",
            valid_from=t2,
            tx_time=t2,
            source="Unverified sender patch",
        )

        # Conflict surfaces instead of silently overwriting.
        open_conflicts = mem.conflicts(t2)
        self.assertEqual(
            open_conflicts[("NorthPier", "key_retention")], ["24 hours", "48 hours"]
        )

        # Misfiled sandbox premise is retracted; dependent proposal is flagged.
        e_sandbox = mem.assert_statement(
            "NorthPier",
            "production_dedup_verified",
            "true",
            valid_from=t1,
            tx_time=t1,
            source="North Pier sandbox report (misfiled)",
        )
        e_draft = mem.assert_statement(
            "NorthPier",
            "proposed_policy",
            "enable_unknown_replay",
            valid_from=t1,
            tx_time=t1,
            source="Draft PR",
            derived_from=(e_sandbox,),
        )
        mem.retract(e_sandbox, tx_time=t3)
        self.assertEqual(mem.dependents(e_sandbox), [e_draft])


if __name__ == "__main__":
    unittest.main()
