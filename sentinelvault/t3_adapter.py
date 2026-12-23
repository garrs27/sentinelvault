"""Terminal 3 live adapter — HONEST STATUS: not yet provisioned.

The public docs (docs.terminal3.io) describe a JavaScript SDK,
`@terminal3/t3n-sdk`: create an organisation, create + fund an agent
(it pays for its own calls), then the data owner signs a member
delegation (`updateMemberDelegation`) granting exactly one function
with read-only scopes (`readOnlyScopes`) and no allowed hosts.
That flow needs a T3 developer key / API key, which this repo does
not have yet — so nothing here fakes a live call.

`t3-live.mjs` in the repo root is the runnable-once-keyed version.
This module only builds the exact wire payloads it will send, so the
grant shape is testable offline.
"""
from __future__ import annotations

from .delegation import Grant


def delegation_payload(grant: Grant) -> dict:
    """Payload for client.updateMemberDelegation(grant) — snake_case wire."""
    return grant.to_wire()


def provisioning_plan() -> list[str]:
    return [
        "1. Claim free Terminal 3 developer key + test credits (docs.terminal3.io).",
        "2. npx -p @terminal3/t3n-sdk t3n org create --name sentinelvault",
        "3. npx -p @terminal3/t3n-sdk t3n agent create --org $ORG_DID  (apiKey shown once)",
        "4. Fund agent: t3n.fundAgent(agentDid, toBaseUnits(5)) — agent pays own calls.",
        "5. Owner signs updateMemberDelegation: function=check, readOnlyScopes, allowed_hosts=[].",
        "6. Agent invoke()s check; credits consumed + unique DIDs = traction proof.",
    ]
