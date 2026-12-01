"""Connector interface (interface "Sync Transactions").

Every data source (bank statements, the owner's own files, the examples) returns the same SyncPayload,
so App Core never needs to know where the numbers came from.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from aheadly.domain import ScheduledItem, Transaction


@dataclass
class SyncPayload:
    account_name: str
    balance: float
    transactions: list[Transaction]
    scheduled_items: list[ScheduledItem] = field(default_factory=list)
    account_kind: str = "bank"  # bank | card (a card's balance is money owed, shown negative)
    holder: str | None = None  # whose account, when the statement says (DECISIONS #62)


class ConnectorNotConfigured(RuntimeError):
    """Raised when a real connector has no credentials; the UI shows 'Connect later'."""


class Connector(Protocol):
    source: str

    def business_profile(self) -> dict: ...

    def sync(self) -> SyncPayload: ...
