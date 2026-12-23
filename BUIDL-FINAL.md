# BUIDL final — copy-paste siap (DoraHacks Terminal 3 Build+Scale Agent Micro Grant)

Deadline: 24 Des 2026 22:59 WIB (15:59 UTC). Submit di:
https://dorahacks.io/hackathon/t3-build-scale-grant/detail

---

**Project name:**
SentinelVault — a trusted agent that verifies without seeing

**Tagline:**
AI agents verify your sensitive documents without ever seeing them: own DID, one read-only delegated function, zero egress, instant revoke.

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

The repo runs offline today (Python stdlib demo + 6/6 tests passing)
implementing the documented T3N grant semantics exactly: one function per
grant row, `scopes: [{path, access: ["read"]}]`, `allowed_hosts: []` =
egress denied, time-boxed window, `Forbidden (function_not_delegated)`
before any grant exists. It also includes `t3-live.mjs`, the
`@terminal3/t3n-sdk` provisioning flow (organisation → agent DID → fund →
`updateMemberDelegation`) ready to run with a developer key so each owner
DID and agent-paid check becomes measurable traction. Local harness metrics
are reported separately from live T3N credits — no inflated numbers.

**GitHub repo:**
https://github.com/garrs27/sentinelvault

**Demo video:**
https://github.com/garrs27/sentinelvault/releases/download/v0.1-demo/sentinelvault-demo.mp4
(release page: https://github.com/garrs27/sentinelvault/releases/tag/v0.1-demo — bila form mewajibkan YouTube/Loom, upload file yang sama lalu ganti URL ini)

**Track/category:**
Terminal 3 Build+Scale Agent Micro Grant

**Team / contact:**
garrs27 (GitHub) — solo builder

**Socials (visibility):**
X post tagging @terminal3io (draft: SOCIAL-DRAFTS.md) + Developer TG
@terminal3developer (draft: SOCIAL-DRAFTS.md)

**Honest status note for judges:**
Local harness = runnable now, demo + tests in repo (`demo-output.txt`,
`test-output.txt`). Live T3N provisioning script (`t3-live.mjs`) is written
against the public SDK docs and runs once the free developer key is issued;
it has not been executed yet, so no live credits/DIDs are claimed.
