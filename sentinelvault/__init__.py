"""SentinelVault — privacy-first agent with scoped, revocable delegation.

Local harness implementing the Terminal 3 member-delegation model
(one function per grant, read-only scopes, no egress by default,
time-boxed window, revocation) so the agent logic can be developed
and demoed without credentials. Live T3N calls live in t3_adapter.py
/ t3-live.mjs and are clearly labelled as not-yet-provisioned.
"""
from .agent import SentinelAgent, Denied
from .vault import Vault
from .delegation import DelegationPolicy, Grant

__all__ = ["SentinelAgent", "Denied", "Vault", "DelegationPolicy", "Grant"]
__version__ = "0.1.0"
