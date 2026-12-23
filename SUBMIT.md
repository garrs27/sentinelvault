# DoraHacks BUIDL submission copy — SentinelVault (ready to paste)

**Project name:** SentinelVault — a trusted agent that verifies without seeing

**Tagline:** AI agents verify your sensitive documents without ever seeing them: own DID, one read-only delegated function, zero egress, instant revoke.

**Description:**
Freelancers and small businesses must hand tax IDs, bank accounts, invoices
and contracts to AI agents to get work verified — and today the agent sees
and can leak every value. SentinelVault fixes that with Terminal 3's
member-delegation model: the agent holds its own DID, the data owner
delegates exactly one read-only function (`check`) scoped to a single
document, with no egress hosts and a 30-day window. The agent answers only
predicates — complete? amount matches? expired? — and never receives or
returns a private value. Every allowed and denied action is recorded in a
tamper-evident, hash-chained audit log; revocation is instant.

The repo runs offline today (Python stdlib demo + 6 tests) implementing the
documented T3N grant semantics exactly, and includes `t3-live.mjs`, the
`@terminal3/t3n-sdk` provisioning flow (organisation → agent DID → fund →
`updateMemberDelegation`) ready to run with a developer key so each owner
DID and agent-paid check becomes measurable traction. Local harness metrics
are reported separately from live T3N credits — no inflated numbers.

**Repo:** https://github.com/garrs27/sentinelvault
**Demo video:** https://github.com/garrs27/sentinelvault/releases/download/v0.1-demo/sentinelvault-demo.mp4
**Track/category:** Terminal 3 Build+Scale Agent Micro Grant
**Socials for visibility (20%):** post tagging @terminal3io + join Developer TG @terminal3developer
