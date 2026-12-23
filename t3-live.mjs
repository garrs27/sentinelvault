// SentinelVault — live Terminal 3 provisioning (run once a developer key exists).
// HONEST STATUS: written against the public docs at docs.terminal3.io
// (member-delegation, create-organisation, SDK reference) but NOT yet executed:
// it needs T3N_API_KEY (free developer key + test credits from Terminal 3).
//   npm i @terminal3/t3n-sdk && T3N_API_KEY=... node t3-live.mjs
//
// Flow (per docs): organisation -> agent (own DID, apiKey shown once) ->
// fund agent (agent pays for its own calls) -> data owner signs a member
// delegation granting exactly ONE function ("check"), read-only scopes,
// no allowed hosts, 30-day window -> agent invoke()s the check.
import { T3nClient, readOnlyScopes, toBaseUnits } from "@terminal3/t3n-sdk";

const apiKey = process.env.T3N_API_KEY;
if (!apiKey) {
  console.error("T3N_API_KEY not set — claim a free Terminal 3 developer key first.");
  process.exit(1);
}

const t3n = new T3nClient({ apiKey });
await t3n.handshake();
const ownerDid = (await t3n.authenticate()).value; // always read DID back, never derive
console.log("owner DID:", ownerDid);

const orgDid = process.env.ORG_DID ?? (await t3n.createOrganisation("sentinelvault")).value;
const agent = await t3n.createAgent(orgDid, { initialCredits: toBaseUnits(5) });
const agentDid = agent.agentDid.value;
console.log("agent DID:", agentDid, "(store agent.apiKey encrypted — shown once)");

const now = Math.floor(Date.now() / 1000);
await t3n.updateMemberDelegation({
  grantee: agentDid,
  contract_id: process.env.TENANT_CONTRACT, // vault-check contract id
  function: "check",
  scopes: readOnlyScopes(["docs/invoice-2026-12/*"]),
  allowed_hosts: [], // no egress
  window: { valid_from_secs: now, valid_until_secs: now + 30 * 86400 },
});
console.log("Delegation signed: check, read-only, no egress, 30 days.");
console.log("Next: agent invoke()s check; credits consumed + unique DIDs = traction.");
