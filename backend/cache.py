"""A tiny in-process TTL cache.

Not Redis — this is an MVP running as a single process, and the goal here
is simply to stop identical searches (the same query fired repeatedly, or
several visitors searching "van gogh" within the same minute) from each
re-fanning-out to 14 upstream APIs. If this app ever runs as multiple
worker processes behind a load balancer, swap this for a shared cache
(Redis/Memcached) — the call sites don't need to change, only this module.
"""
import time
from typing import Any


class TTLCache:
    def __init__(self, ttl_seconds: float = 300, max_entries: int = 512):
        self.ttl = ttl_seconds
        self.max_entries = max_entries
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str):
        entry = self._store.get(key)
        if not entry:
            return None
        expires_at, value = entry
        if time.monotonic() >= expires_at:
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any):
        if len(self._store) >= self.max_entries:
            # Cheap eviction: drop the oldest entry rather than tracking LRU.
            oldest_key = min(self._store, key=lambda k: self._store[k][0], default=None)
            if oldest_key is not None:
                self._store.pop(oldest_key, None)
        self._store[key] = (time.monotonic() + self.ttl, value)
