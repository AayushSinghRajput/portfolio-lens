from __future__ import annotations

import threading
import time
from typing import Any

DEFAULT_TTL_SECONDS = 300.0

_lock = threading.RLock()
_store: dict[tuple[Any, ...], tuple[float, Any]] = {}


def get_cached(key: tuple[Any, ...]) -> Any | None:
    now = time.monotonic()
    with _lock:
        entry = _store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if now >= expires_at:
            _store.pop(key, None)
            return None
        return value


def set_cached(key: tuple[Any, ...], value: Any, ttl_seconds: float = DEFAULT_TTL_SECONDS) -> Any:
    with _lock:
        _store[key] = (time.monotonic() + ttl_seconds, value)
    return value


def invalidate_all_caches() -> None:
    with _lock:
        _store.clear()
