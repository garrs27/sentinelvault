"""SentinelAgent — the trusted agent itself.

Real problem: freelancers / small businesses must hand sensitive
documents (tax ID, bank account, invoices, contracts) to AI agents
to get work verified, but the agent should never SEE or leak the
values. SentinelVault's agent holds its own DID, is delegated
exactly one read-only function (`check`), has no egress hosts, and
answers only predicates: present? matches? expired? complete?

Local DIDs here are `did:t3n:local:<hash>` placeholders for the demo
harness. On live T3N the DID is minted by the organisation flow and
read back from the authenticated session — never hard-coded
(docs.terminal3.io member-delegation). See t3_adapter.py.
"""
from __future__ import annotations

import hashlib
import os
import time

from .audit import AuditLog
from .delegation import DelegationPolicy, Grant
from .vault import Vault

CONTRACT_ID = "sentinelvault:vault-check"


class Denied(Exception):
    pass


def local_did(label: str) -> str:
    digest = hashlib.sha256(f"{label}:{os.urandom(8).hex()}".encode()).hexdigest()[:32]
    return f"did:t3n:local:{digest}"


class SentinelAgent:
    def __init__(self, owner_label: str = "owner", agent_label: str = "sentinel-agent"):
        self.owner_did = local_did(owner_label)
        self.agent_did = local_did(agent_label)
        self.vault = Vault(self.owner_did)
        self.policy = DelegationPolicy(self.owner_did)
        self.audit = AuditLog()
        self.credits_used = 0          # local harness metering (1 credit / check)
        self.unique_users: set[str] = set()

    # --- owner side ---
    def owner_store(self, doc_id: str, fields: dict[str, str],
                    expires_at: int | None = None) -> None:
        self.vault.store(doc_id, fields, expires_at)
        self.audit.append(self.owner_did, "store", doc_id, "ok")

    def owner_delegate_check(self, doc_id: str, days: int = 30) -> Grant:
        now = int(time.time())
        grant = self.policy.grant(Grant(
            grantee=self.agent_did, contract_id=CONTRACT_ID, function="check",
            scopes=[{"path": f"docs/{doc_id}/*", "access": ["read"]}],
            allowed_hosts=[],                      # no egress, ever
            valid_from_secs=now, valid_until_secs=now + days * 86400))
        self.audit.append(self.owner_did, "delegate",
                          f"check docs/{doc_id}/* {days}d read-only no-egress", "ok")
        return grant

    def owner_revoke(self) -> None:
        removed = self.policy.revoke(self.agent_did)
        self.audit.append(self.owner_did, "revoke", f"{removed} grant(s)", "ok")

    # --- agent side: the ONLY delegated function ---
    def check(self, doc_id: str, required_fields: list[str],
              expect: dict[str, str] | None = None,
              egress_host: str | None = None) -> dict:
        ok, reason = self.policy.authorize(
            self.agent_did, CONTRACT_ID, "check", f"docs/{doc_id}/fields",
            host=egress_host)
        if not ok:
            self.audit.append(self.agent_did, "check", doc_id, f"DENIED {reason}")
            raise Denied(reason)
        self.credits_used += 1
        self.unique_users.add(self.owner_did)
        result = {
            "doc_id": doc_id,
            "complete": all(self.vault.has_field(doc_id, f) for f in required_fields),
            "missing": [f for f in required_fields if not self.vault.has_field(doc_id, f)],
            "expired": self.vault.is_expired(doc_id),
            "matches": {f: self.vault.field_matches(doc_id, f, v)
                        for f, v in (expect or {}).items()},
            # Values are never returned — only predicates.
            "values_exposed": False,
        }
        self.audit.append(self.agent_did, "check", doc_id,
                          f"ok complete={result['complete']} expired={result['expired']}")
        return result

    def metrics(self) -> dict:
        """Traction proof in the grant's own terms, honestly split:
        local harness numbers are NOT live T3N credits/DIDs."""
        return {
            "local_harness": {"checks": self.credits_used,
                              "unique_owner_dids": len(self.unique_users),
                              "audit_entries": len(self.audit.entries),
                              "audit_chain_valid": self.audit.verify()},
            "live_t3n": {"provisioned": False,
                         "credits_consumed": None, "unique_dids": None,
                         "note": "Requires T3 developer key; see t3-live.mjs"},
        }
