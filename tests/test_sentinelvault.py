import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from sentinelvault import SentinelAgent, Denied
from sentinelvault.delegation import DelegationPolicy, Grant


def make_agent():
    a = SentinelAgent()
    a.owner_store("inv", {"tax_id": "09.1", "amount_idr": "100"})
    return a


def test_no_delegation_no_access():
    with pytest.raises(Denied, match="function_not_delegated"):
        make_agent().check("inv", ["tax_id"])


def test_delegated_check_returns_predicates_only():
    a = make_agent(); a.owner_delegate_check("inv")
    r = a.check("inv", ["tax_id", "bank_account"], expect={"amount_idr": "100"})
    assert r["complete"] is False and r["missing"] == ["bank_account"]
    assert r["matches"] == {"amount_idr": True} and r["values_exposed"] is False
    assert "09.1" not in str(r)


def test_egress_denied_and_scope_denied():
    a = make_agent(); a.owner_delegate_check("inv")
    a.owner_store("passport", {"number": "X1"})
    with pytest.raises(Denied, match="egress_denied"):
        a.check("inv", ["tax_id"], egress_host="evil.example.com")
    with pytest.raises(Denied):
        a.check("passport", ["number"])


def test_revoke_and_expiry():
    a = make_agent(); a.owner_delegate_check("inv"); a.owner_revoke()
    with pytest.raises(Denied):
        a.check("inv", ["tax_id"])
    p = DelegationPolicy("did:owner")
    p.grant(Grant("did:agent", "c", "check",
                  [{"path": "docs/inv/*", "access": ["read"]}],
                  valid_until_secs=int(time.time()) - 1))
    ok, reason = p.authorize("did:agent", "c", "check", "docs/inv/fields")
    assert not ok and reason == "member_delegation_expired"


def test_write_grant_refused_fail_closed():
    p = DelegationPolicy("did:owner")
    with pytest.raises(ValueError, match="read-only"):
        p.grant(Grant("did:agent", "c", "check",
                      [{"path": "docs/inv/*", "access": ["read", "write"]}]))


def test_vault_export_has_no_plaintext_and_audit_chain():
    a = make_agent(); a.owner_delegate_check("inv"); a.check("inv", ["tax_id"])
    assert "09.1" not in a.vault.export_sealed()
    assert a.audit.verify() is True
    a.audit.entries[0]["detail"] = "tampered"
    assert a.audit.verify() is False
