"""Bounded in-memory LRU cache helper for deterministic ML outputs."""

from __future__ import annotations

from collections import OrderedDict
from typing import Any


class BoundedLRUCache:
    def __init__(self, max_size: int = 128) -> None:
        self.max_size = max(1, max_size)
        self._store: OrderedDict[str, Any] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> Any | None:
        if key not in self._store:
            self.misses += 1
            return None
        self._store.move_to_end(key)
        self.hits += 1
        return self._store[key]

    def set(self, key: str, value: Any) -> None:
        if key in self._store:
            self._store.move_to_end(key)
        self._store[key] = value
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)

    def clear(self) -> None:
        self._store.clear()
        self.hits = 0
        self.misses = 0

    def stats(self) -> dict[str, int]:
        return {"size": len(self._store), "max_size": self.max_size, "hits": self.hits, "misses": self.misses}
