from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar


T = TypeVar("T")


@dataclass(slots=True)
class LatestRequestSlot(Generic[T]):
    """Single-flight request slot: one active request and only the newest pending one."""

    active: bool = False
    pending: T | None = None

    def offer(self, request: T) -> bool:
        if self.active:
            self.pending = request
            return False
        self.active = True
        return True

    def complete(self) -> T | None:
        request = self.pending
        self.pending = None
        self.active = request is not None
        return request

    def cancel_pending(self) -> None:
        self.pending = None
