"""Encrypted-at-rest document vault.

Private field values are never stored in plaintext and never returned
by the agent's `check` function. Values are sealed with an
HMAC-SHA256 keystream (stdlib-only demo cipher — production should
use the Terminal 3 TEE vault contract, see t3_adapter.py) and the
vault only exposes presence / equality / expiry predicates.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time


def _keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    out = b""
    counter = 0
    while len(out) < length:
        out += hmac.new(key, nonce + counter.to_bytes(4, "big"), hashlib.sha256).digest()
        counter += 1
    return out[:length]


class Vault:
    def __init__(self, owner_did: str, master_key: bytes | None = None):
        self.owner_did = owner_did
        self._key = master_key or os.urandom(32)
        self._docs: dict[str, dict] = {}

    def store(self, doc_id: str, fields: dict[str, str], expires_at: int | None = None) -> str:
        sealed = {}
        for name, value in fields.items():
            nonce = os.urandom(16)
            raw = value.encode()
            cipher = bytes(a ^ b for a, b in zip(raw, _keystream(self._key, nonce, len(raw))))
            sealed[name] = {
                "nonce": nonce.hex(),
                "cipher": cipher.hex(),
                # Salted commitment lets `check` verify equality without decrypting.
                "commit": hmac.new(self._key, f"{doc_id}:{name}:{value}".encode(),
                                   hashlib.sha256).hexdigest(),
            }
        self._docs[doc_id] = {"fields": sealed, "expires_at": expires_at,
                              "stored_at": int(time.time())}
        return doc_id

    # --- predicates only: no plaintext ever leaves the vault ---
    def has_field(self, doc_id: str, field: str) -> bool:
        return field in self._docs.get(doc_id, {}).get("fields", {})

    def field_matches(self, doc_id: str, field: str, candidate: str) -> bool:
        entry = self._docs.get(doc_id, {}).get("fields", {}).get(field)
        if not entry:
            return False
        expect = hmac.new(self._key, f"{doc_id}:{field}:{candidate}".encode(),
                          hashlib.sha256).hexdigest()
        return hmac.compare_digest(expect, entry["commit"])

    def is_expired(self, doc_id: str, now: int | None = None) -> bool:
        exp = self._docs.get(doc_id, {}).get("expires_at")
        return bool(exp and (now or int(time.time())) > exp)

    def field_names(self, doc_id: str) -> list[str]:
        return sorted(self._docs.get(doc_id, {}).get("fields", {}))

    def export_sealed(self) -> str:
        """What an auditor / storage layer sees: ciphertext + commitments only."""
        return json.dumps({"owner_did": self.owner_did, "docs": self._docs},
                          indent=2, sort_keys=True)
