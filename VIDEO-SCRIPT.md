# Demo video script — SentinelVault (<2 minutes, screen-record terminal)

**0:00–0:15 Hook (face or voiceover over title):**
"To get an AI agent to verify my invoice, I used to hand it my tax ID and
bank account. SentinelVault's agent verifies documents it can never see."

**0:15–0:35 Problem + identity:** run `python3 demo.py`, pause at DIDs.
"Owner and agent each have their own DID. The owner seals the invoice —
values are never stored in plaintext."

**0:35–0:55 Denied by default:** highlight step [2].
"Before delegation, the agent is refused: authentication is not
authorization — `function_not_delegated`, exactly like T3N."

**0:55–1:20 Scoped delegation + check:** highlight steps [3]–[4].
"The owner delegates one read-only function, one document, no egress
hosts, 30 days. The agent answers: complete, amount matches, not expired —
and exposes zero values. A wrong amount guess just returns false."

**1:20–1:40 Attacks fail:** highlight steps [5]–[7].
"Egress attempt: denied. A different document: denied. Revoke: access
dies instantly, no key rotation. Every attempt is in a hash-chained
audit log."

**1:40–1:55 Close:** show metrics + README honest-status table.
"Local harness runs today; `t3-live.mjs` provisions the same flow on
Terminal 3 so every owner DID and agent-paid check is real traction.
SentinelVault — trusted agents for private data. @terminal3io"

Recording notes: 1080p terminal, font ≥16pt, trim pauses, total ≤1:55.
Upload unlisted/public (YouTube/Loom) and paste URL into SUBMIT.md + BUIDL form.
