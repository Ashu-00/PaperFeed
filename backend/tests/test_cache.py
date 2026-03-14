import time
from unittest.mock import patch
from cache import TTLCache

def test_set_and_get():
    c = TTLCache(ttl_seconds=60)
    c.set("k", "v")
    assert c.get("k") == "v"

def test_missing_returns_none():
    assert TTLCache().get("nope") is None

def test_ttl_expiry():
    c = TTLCache(ttl_seconds=1)
    c.set("k", "v")
    with patch("time.monotonic", return_value=time.monotonic() + 2):
        assert c.get("k") is None

def test_overwrite():
    c = TTLCache()
    c.set("k", "a")
    c.set("k", "b")
    assert c.get("k") == "b"
