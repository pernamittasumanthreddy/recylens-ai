"""Tests for bounded LRU cache eviction and hit tracking."""

from ml_engine.utils.cache import BoundedLRUCache


def test_lru_eviction_and_hits():
    cache = BoundedLRUCache(max_size=2)
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.get("a") == 1
    cache.set("c", 3)  # evicts b
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert cache.stats()["size"] == 2
    assert cache.stats()["hits"] == 2
