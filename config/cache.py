# config/cache.py
import time
from typing import Optional

CACHE = {}

def load_cache(key: str):
    """Lấy cache nếu còn hạn."""
    entry = CACHE.get(key)
    if not entry:
        return None

    value, expire_at = entry

    # TTL hết hạn
    if expire_at is not None and time.time() > expire_at:
        del CACHE[key]
        return None

    return value


def save_cache(key: str, value, ttl: Optional[int] = None):
    """Lưu cache với TTL (giây)."""
    expire_at = time.time() + ttl if ttl is not None else None
    CACHE[key] = (value, expire_at)


def clear_cache(key: Optional[str] = None):
    """Xoá cache theo key hoặc xoá toàn bộ."""
    if key:
        CACHE.pop(key, None)
    else:
        CACHE.clear()
