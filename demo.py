#!/usr/bin/env python3
"""SentinelVault demo — runs offline, stdlib only:  python3 demo.py"""
import json
import time

from sentinelvault import SentinelAgent, Denied
from sentinelvault.t3_adapter import delegation_payload

print("=== SentinelVault: a trusted agent that verifies without seeing ===")
agent = SentinelAgent(owner_label="freelancer-owner")
print(f"owner DID : {agent.owner_did}")
print(f"agent DID : {agent.agent_did}  (its own identity, separate from owner)")

# 1. Owner seals a sensitive invoice. Values never stored in plaintext.
agent.owner_store("invoice-2026-12", {
    "tax_id": "09.123.456.7-890.000",
    "bank_account": "1234567890",
    "amount_idr": "4500000",
    "client": "PT Contoh Sejahtera",
}, expires_at=int(time.time()) + 90 * 86400)
print("\n[1] Owner sealed invoice-2026-12 (tax_id, bank_account, amount, client)")

# 2. Before delegation, the agent is refused — authentication != authorization.
try:
    agent.check("invoice-2026-12", ["tax_id"])
except Denied as e:
    print(f"[2] Check BEFORE delegation -> DENIED: {e}")

# 3. Owner delegates exactly ONE read-only function, no egress, 30 days.
grant = agent.owner_delegate_check("invoice-2026-12", days=30)
print(f"\n[3] Owner delegated: {json.dumps(delegation_payload(grant))}")

# 4. Agent verifies completeness + amount WITHOUT seeing any value.
result = agent.check("invoice-2026-12",
                     required_fields=["tax_id", "bank_account", "amount_idr"],
                     expect={"amount_idr": "4500000"})
print(f"[4] Agent check -> {json.dumps(result)}")

wrong = agent.check("invoice-2026-12", ["tax_id"], expect={"amount_idr": "999"})
print(f"    Wrong amount guess -> matches={wrong['matches']} (value still hidden)")

# 5. Egress attempt is denied: the grant has no allowed hosts.
try:
    agent.check("invoice-2026-12", ["tax_id"], egress_host="evil.example.com")
except Denied as e:
    print(f"[5] Egress attempt -> DENIED: {e}")

# 6. A document outside the delegated scope is denied.
agent.owner_store("passport", {"number": "X1234567"})
try:
    agent.check("passport", ["number"])
except Denied as e:
    print(f"[6] Out-of-scope doc -> DENIED: {e}")

# 7. Revocation is instant; the agent key itself never changes.
agent.owner_revoke()
try:
    agent.check("invoice-2026-12", ["tax_id"])
except Denied as e:
    print(f"[7] After revoke -> DENIED: {e}")

print(f"\n[8] Audit chain valid: {agent.audit.verify()} "
      f"({len(agent.audit.entries)} entries, no private values logged)")
print(f"[9] Metrics: {json.dumps(agent.metrics(), indent=2)}")
print("\nDemo OK — predicates answered, zero values exposed.")
