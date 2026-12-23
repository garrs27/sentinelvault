# Social drafts — SentinelVault (ready to copy, NOT yet posted)

Repo: https://github.com/garrs27/sentinelvault
Grant: https://dorahacks.io/hackathon/t3-build-scale-grant/detail

## X post (main, tag @terminal3io — visibility 20%)

Building SentinelVault for the @terminal3io Build+Scale Agent Micro Grant 🔐

An AI agent that verifies your invoice/tax/bank docs WITHOUT ever seeing them: own DID, one read-only delegated function, zero egress, instant revoke.

Demo + code 👇
https://github.com/garrs27/sentinelvault

## X thread (optional follow-ups)

1/ The problem: to get an agent to check "is this invoice complete? does the amount match?" you hand it your tax ID and bank account. It sees — and can leak — everything.

2/ SentinelVault: owner seals the doc, delegates exactly ONE read-only function (`check`), scoped to one document, no egress hosts, 30-day window — Terminal 3 member-delegation model. Before delegation: `function_not_delegated`. Denied by default.

3/ The agent answers predicates only: complete ✅ amount matches ✅ not expired ✅ — `values_exposed: false`. Egress attempt: denied. Other doc: denied. Revoke: access dies instantly. Every attempt in a hash-chained audit log.

4/ Honest status: local harness runs today (demo + 6/6 tests, stdlib only). `t3-live.mjs` provisions the same flow on @terminal3io T3N (@terminal3/t3n-sdk) once our developer key lands — each owner DID + agent-paid check = real traction. No inflated numbers.

## Telegram draft — @terminal3developer (join + post)

Hi everyone 👋 Building SentinelVault for the Terminal 3 Build+Scale Agent Micro Grant.

SentinelVault is a trusted agent that verifies sensitive documents (invoice, tax ID, bank account) without ever seeing the values: the agent holds its own DID, the owner delegates exactly one read-only function (`check`) scoped to a single document, no egress hosts, 30-day window — following the T3 member-delegation model. Predicate-only answers, instant revoke, hash-chained audit log.

Local harness runs today (demo + 6/6 tests): https://github.com/garrs27/sentinelvault
Next step: provision live on T3N via @terminal3/t3n-sdk (`t3-live.mjs` in repo) once our developer key is ready, so owner DIDs + agent-paid checks become measurable traction.

Feedback welcome — especially on the delegation scope shape. Thanks!
