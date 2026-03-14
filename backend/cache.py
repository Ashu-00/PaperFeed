import time
from typing import TypeVar, Generic

T = TypeVar("T")

class TTLCache(Generic[T]):
    def __init__(self, ttl_seconds: int = 3600):
        self._store: dict[str, tuple[T, float]] = {}
        self._ttl = ttl_seconds

    def get(self, key: str) -> T | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: T) -> None:
        self._store[key] = (value, time.monotonic() + self._ttl)
