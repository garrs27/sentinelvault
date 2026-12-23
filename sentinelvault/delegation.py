"""Member-delegation policy — mirrors Terminal 3's documented grant shape.

Reference: https://docs.terminal3.io/developers/adk/get-started/member-delegation
- One grant confers exactly ONE function (SDK >= 5.19.0).
- scopes: list of {path, access}; only "read" is enforced upstream,
  so SentinelVault refuses write/delete grants outright (fail-closed).
- allowed_hosts omitted = no egress (host/http.egress_denied upstream).
- window: {valid_from_secs, valid_until_secs} time-box.
- Revocation = writing grants: [] (member-delegation-update replaces
  the whole document); here revoke() drops the grantee's rows.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class Grant:
    grantee: str                 # agent DID
    contract_id: str
    function: str                # exactly one function per grant row
    scopes: list[dict]           # [{"path": "docs/invoice/*", "access": ["read"]}]
    allowed_hosts: list[str] = field(default_factory=list)  # empty = no egress
    valid_from_secs: int | None = None
    valid_until_secs: int | None = None

    def to_wire(self) -> dict:
        """snake_case wire shape exactly as T3N expects it."""
        wire = {"grantee": self.grantee, "contract_id": self.contract_id,
                "function": self.function, "scopes": self.scopes,
                "allowed_hosts": self.allowed_hosts}
        window = {}
        if self.valid_from_secs is not None:
            window["valid_from_secs"] = self.valid_from_secs
        if self.valid_until_secs is not None:
            window["valid_until_secs"] = self.valid_until_secs
        if window:
            wire["window"] = window
        return wire


class DelegationPolicy:
    def __init__(self, owner_did: str):
        self.owner_did = owner_did
        self.grants: list[Grant] = []

    def grant(self, grant: Grant) -> Grant:
        for scope in grant.scopes:
            bad = set(scope.get("access", [])) - {"read"}
            if bad:
                raise ValueError(
                    f"fail-closed: SentinelVault only issues read-only grants, got {bad}")
        # One row per (grantee, contract_id, function); later row replaces earlier.
        self.grants = [g for g in self.grants if not (
            g.grantee == grant.grantee and g.contract_id == grant.contract_id
            and g.function == grant.function)]
        self.grants.append(grant)
        return grant

    def revoke(self, grantee: str) -> int:
        before = len(self.grants)
        self.grants = [g for g in self.grants if g.grantee != grantee]
        return before - len(self.grants)

    def authorize(self, grantee: str, contract_id: str, function: str,
                  path: str, host: str | None = None,
                  now: int | None = None) -> tuple[bool, str]:
        """Returns (allowed, reason). Deny reasons mirror T3N node wording."""
        now = now or int(time.time())
        for g in self.grants:
            if (g.grantee, g.contract_id, g.function) != (grantee, contract_id, function):
                continue
            if g.valid_from_secs and now < g.valid_from_secs:
                return False, "member_delegation_not_yet_valid"
            if g.valid_until_secs and now > g.valid_until_secs:
                return False, "member_delegation_expired"
            if not any(_path_matches(s["path"], path) and "read" in s["access"]
                       for s in g.scopes):
                return False, f"scope_not_granted: {path}"
            if host is not None and host not in g.allowed_hosts:
                return False, "host/http.egress_denied"
            return True, "ok"
        return False, (f"Forbidden (function_not_delegated): {grantee} not permitted "
                       f"to act on behalf of {self.owner_did} for {function}")


def _path_matches(pattern: str, path: str) -> bool:
    if pattern.endswith("/*"):
        return path.startswith(pattern[:-1])
    return pattern == path
