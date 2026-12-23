# SentinelVault — a trusted agent that verifies without seeing

![Python](https://img.shields.io/badge/python-stdlib--only-blue) ![Tests](https://img.shields.io/badge/tests-6%20passing-brightgreen) ![Egress](https://img.shields.io/badge/egress-zero-red) ![Status](https://img.shields.io/badge/status-local%20harness%20%2B%20live--ready-orange)

**Terminal 3 Build+Scale Agent Micro Grant submission**
(DoraHacks: https://dorahacks.io/hackathon/t3-build-scale-grant/detail)

## The problem
Freelancers and small businesses must hand sensitive documents — tax ID,
bank account, invoices, contracts — to AI agents to get work verified
("is this invoice complete? does the amount match the contract? has it
expired?"). Today that means the agent *sees and can leak* the values.

## The solution
SentinelVault's agent holds **its own DID**, separate from the data owner.
The owner delegates exactly **one read-only function** — `check` — scoped
to one document, with **no egress hosts** and a **30-day window**, using
Terminal 3's member-delegation model. The agent answers only predicates
(present? matches? expired? complete?) and **never receives or returns a
private value**. Revocation is instant and doesn't rotate the agent's key.
Every action — allowed or denied — lands in a hash-chained audit log.

This mirrors the documented T3N semantics exactly
(https://docs.terminal3.io/developers/adk/get-started/member-delegation):
one function per grant row, `scopes: [{path, access: ["read"]}]`,
`allowed_hosts: []` = egress denied, `window` time-box,
`Forbidden (function_not_delegated)` before any grant exists.

## Run it (offline, stdlib only)
```bash
python3 demo.py            # full story: seal → denied → delegate → check → egress denied → revoke
python3 -m pytest tests/   # 6 tests (or see test-output.txt)
```

## Honest status — local harness vs live T3N
| | Local harness (this repo, runs now) | Live T3N |
|---|---|---|
| Agent identity | `did:t3n:local:*` placeholder | Org-minted DID via `@terminal3/t3n-sdk` |
| Delegation | Same grant shape/enforcement as docs | `updateMemberDelegation` signed by owner |
| Vault | Sealed fields + HMAC commitments | TEE vault contract |
| Metering | 1 local credit/check, metrics split honestly | Agent pays own calls; credits + unique DIDs = traction |
| Status | ✅ demo + tests pass (`demo-output.txt`) | ⏳ needs free T3 developer key — runnable script in `t3-live.mjs`, **not yet executed** |

Nothing here fakes a live call. `t3-live.mjs` is written against the
public SDK docs (`createOrganisation`, `createAgent`, `fundAgent`,
`updateMemberDelegation`, `readOnlyScopes`) and runs once `T3N_API_KEY`
is set. Traction metrics in `agent.metrics()` keep local counts strictly
separate from live T3N credits/DIDs.

## Why this fits the grant
- **Governance/trust/security/privacy**: scoped, revocable, read-only,
  no-egress delegation is the core product, not a wrapper.
- **Real users**: document verification for freelancers/SMEs who cannot
  paste tax/bank data into a chatbot.
- **Adoption path**: each owner = one DID, each check = credits consumed
  by the agent itself — the grant's own traction metric, by design.

## Layout
```
sentinelvault/agent.py       agent + owner flow, metrics
sentinelvault/delegation.py  T3N-shaped grants, fail-closed read-only
sentinelvault/vault.py       sealed fields, predicate-only access
sentinelvault/audit.py       hash-chained audit log
sentinelvault/t3_adapter.py  wire payloads + provisioning plan (honest status)
t3-live.mjs                  live SDK provisioning (needs developer key)
demo.py / tests/             runnable demo + 6 tests
```
