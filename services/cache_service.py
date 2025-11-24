from config.cache import load_cache, save_cache, clear_cache

def get_or_set(key: str, loader_func, ttl: int = 300):
    """Nếu có cache thì dùng, nếu không thì gọi loader_func để tạo."""
    data = load_cache(key)
    if data is not None:
        return data

    data = loader_func()
    save_cache(key, data, ttl)
    return data

def invalidate(key: str = None):
    clear_cache(key)
