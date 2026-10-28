"""Offline demo: the committed snapshots stand in for the website and the CRM. No token, no network.

    DEMO=1 uvicorn review_app.app:app --port 8000

Approvals write to an in-memory CRM, so the full flow (propose -> review -> write -> re-run) works and
resets on restart.
"""
import copy
import json
import uuid
from . import config, store
from .matcher import propose

FIX = config.ROOT / "fixtures"


def _load(name):
    return json.load(open(FIX / name))


class FakeCRM:
    """Same interface as crm.CRM, backed by the pre-sync CRM snapshot."""

    def __init__(self):
        self.accounts = {a["account_id"]: a for a in copy.deepcopy(_load("crm_before_sync.json"))}
        self._contacts = _load("contacts_before_sync.json")

    def all_accounts(self):
        return [dict(a) for a in self.accounts.values()]

    def get(self, account_id):
        return {"data": dict(self.accounts[account_id])}

    def create(self, fields):
        acct = {k: "" for k in next(iter(self.accounts.values()))} | {"lifetime_revenue": 0, "outstanding_ar": 0}
        acct |= fields | {"account_id": "001DEMO" + uuid.uuid4().hex[:11].upper(), "status": fields.get("status", "Active")}
        self.accounts[acct["account_id"]] = acct
        return {"data": dict(acct)}

    def update(self, account_id, fields):
        self.accounts[account_id] |= fields
        return {"data": dict(self.accounts[account_id])}

    def contacts(self):
        counts, names = {}, {}
        for c in self._contacts:
            if c.get("is_active", True):
                counts[c["account_id"]] = counts.get(c["account_id"], 0) + 1
                names.setdefault(c["account_id"], []).append(c["name"])
        return counts, names


def run(db, crm):
    """One pipeline run against the snapshot website and the in-memory CRM."""
    web, accts = _load("website_snapshot.json"), crm.all_accounts()
    out = propose(web, accts, *crm.contacts())
    run_id = store.record_run(db, len(web), len(accts), out["summary"])
    return store.upsert_proposals(db, run_id, out["proposals"])


def start():
    crm, db = FakeCRM(), store.connect(":memory:")
    run(db, crm)
    return db, crm
