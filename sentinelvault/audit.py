"""Tamper-evident, hash-chained audit log.

Every agent action (allowed or denied) is appended with the SHA-256
of the previous entry. No private values are logged — only DIDs,
function names, paths and verdicts.
"""
from __future__ import annotations

import hashlib
import json
import time


class AuditLog:
    def __init__(self):
        self.entries: list[dict] = []

    def append(self, actor_did: str, action: str, detail: str, verdict: str) -> dict:
        prev = self.entries[-1]["hash"] if self.entries else "0" * 64
        entry = {"seq": len(self.entries), "ts": int(time.time()),
                 "actor": actor_did, "action": action, "detail": detail,
                 "verdict": verdict, "prev": prev}
        entry["hash"] = hashlib.sha256(
            json.dumps(entry, sort_keys=True).encode()).hexdigest()
        self.entries.append(entry)
        return entry

    def verify(self) -> bool:
        prev = "0" * 64
        for entry in self.entries:
            if entry["prev"] != prev:
                return False
            body = {k: v for k, v in entry.items() if k != "hash"}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != entry["hash"]:
                return False
            prev = entry["hash"]
        return True
